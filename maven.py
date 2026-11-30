"""Read Maven POMs over HTTP using the Python standard library."""

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

from config import COMPONENT, COORDINATE

PROPERTY = re.compile(r'\$\{([^{}]+)\}')
Artifact = tuple[str, str, str]
MAX_POM_BYTES = 4 * 1024 * 1024


class MavenError(ValueError):
    pass


class PomTreeBuilder(ET.TreeBuilder):
    def doctype(self, name, public_id, system_id):
        raise MavenError('DTD в POM не поддерживается')


@dataclass(frozen=True)
class Dependency:
    group: str
    name: str
    version: str = ''
    scope: str = ''
    kind: str = 'jar'
    classifier: str = ''
    optional: bool = False
    exclusions: frozenset[tuple[str, str]] = frozenset()

    @property
    def identity(self) -> tuple[str, str, str, str]:
        return self.group, self.name, self.kind, self.classifier

    @property
    def artifact(self) -> Artifact:
        return checked_artifact(self.group, self.name, self.version)

    def with_defaults(self, managed: 'Dependency | None') -> 'Dependency':
        if managed is None:
            return self
        return Dependency(self.group, self.name, self.version or managed.version,
                          self.scope or managed.scope, self.kind, self.classifier,
                          self.optional, self.exclusions | managed.exclusions)


@dataclass
class Model:
    properties: dict[str, str]
    managed: dict[tuple[str, str, str, str], Dependency]
    dependencies: dict[tuple[str, str, str, str], Dependency]


def checked_artifact(group: str, name: str, version: str) -> Artifact:
    if (not all(COORDINATE.fullmatch(piece) for piece in group.split('.'))
            or not COORDINATE.fullmatch(name) or not COMPONENT.fullmatch(version)):
        raise MavenError(f'ожидаются координаты пакета с фиксированной версией: {group}:{name}:{version}')
    if version.endswith('-SNAPSHOT') or version in {'LATEST', 'RELEASE'}:
        raise MavenError(f'ожидается опубликованная фиксированная версия: {group}:{name}:{version}')
    return group, name, version


def read_dependencies(parent: ET.Element, path: str, properties: dict[str, str]):
    def value(element: ET.Element, field: str, default: str = '') -> str:
        result = (element.findtext(field) or default).strip()
        for _ in range(32):
            updated = PROPERTY.sub(lambda match: properties.get(match[1], match[0]), result)
            if updated == result:
                return updated
            result = updated
        raise MavenError(f'слишком глубокая подстановка свойств в {field}')

    for item in parent.findall(path):
        exclusions = frozenset((value(entry, 'groupId'), value(entry, 'artifactId'))
                               for entry in item.findall('exclusions/exclusion'))
        kind = value(item, 'type', 'jar')
        classifier = value(item, 'classifier')
        if not COORDINATE.fullmatch(kind) or (classifier and not COORDINATE.fullmatch(classifier)):
            raise MavenError(f'некорректный тип или классификатор зависимости: {kind!r}, {classifier!r}')
        yield Dependency(value(item, 'groupId'), value(item, 'artifactId'),
                         value(item, 'version'), value(item, 'scope'), kind, classifier,
                         value(item, 'optional').lower() == 'true', exclusions)


class MavenRepository:
    def __init__(self, url: str):
        self.url = url.rstrip('/')
        self.cache: dict[Artifact, Model] = {}
        self.active: set[Artifact] = set()

    def read_pom(self, artifact: Artifact) -> ET.Element:
        group, name, version = artifact
        parts = (*group.split('.'), name, version, f'{name}-{version}.pom')
        url = self.url + '/' + '/'.join(quote(part, safe='') for part in parts)
        try:
            with urlopen(url, timeout=20) as response:
                data = response.read(MAX_POM_BYTES + 1)
            if len(data) > MAX_POM_BYTES:
                raise MavenError(f'размер POM превышает {MAX_POM_BYTES} байт: {url}')
            root = ET.fromstring(data, parser=ET.XMLParser(target=PomTreeBuilder()))
        except (URLError, OSError, ET.ParseError, MavenError) as error:
            raise MavenError(f'не удалось прочитать POM {url}: {error}') from error
        for element in root.iter():
            element.tag = element.tag.split('}', 1)[-1]
        if root.tag != 'project':
            raise MavenError(f'в POM отсутствует корневой элемент project: {url}')
        return root

    def model(self, artifact: Artifact) -> Model:
        if artifact in self.cache:
            return self.cache[artifact]
        if artifact in self.active:
            raise MavenError(f'цикл в цепочке родительских POM или BOM: {":".join(artifact)}')
        self.active.add(artifact)
        try:
            model = self.build_model(artifact)
            self.cache[artifact] = model
            return model
        finally:
            self.active.remove(artifact)

    def build_model(self, artifact: Artifact) -> Model:
        group, name, version = artifact
        root = self.read_pom(artifact)
        parent_element = root.find('parent')
        inherited = Model({}, {}, {})
        properties = {}
        if parent_element is not None:
            parent = checked_artifact(*((parent_element.findtext(field) or '').strip()
                                        for field in ('groupId', 'artifactId', 'version')))
            inherited = self.model(parent)
            for field, part in zip(('groupId', 'artifactId', 'version'), parent):
                properties['project.parent.' + field] = part
                properties['parent.' + field] = part

        local_properties = root.find('properties')
        properties = {**inherited.properties, **properties}
        if local_properties is not None:
            properties.update((item.tag, (item.text or '').strip()) for item in local_properties)
        for field, part in zip(('groupId', 'artifactId', 'version'), (group, name, version)):
            properties[field] = part
            properties['project.' + field] = part
            properties['pom.' + field] = part

        managed = inherited.managed.copy()
        imported = {}
        declared = {}
        for dep in read_dependencies(root, 'dependencyManagement/dependencies/dependency', properties):
            if dep.scope == 'import' and dep.kind == 'pom':
                bom = self.model(dep.with_defaults(managed.get(dep.identity)).artifact)
                for key, entry in bom.managed.items():
                    imported.setdefault(key, entry)
            else:
                declared[dep.identity] = dep.with_defaults(managed.get(dep.identity))
        for key, entry in imported.items():
            managed.setdefault(key, entry)
        managed.update(declared)

        dependencies = inherited.dependencies.copy()
        for dep in read_dependencies(root, 'dependencies/dependency', properties):
            defaults = dependencies.get(dep.identity) or managed.get(dep.identity)
            dependencies[dep.identity] = dep.with_defaults(defaults)
        return Model(properties, managed, dependencies)

    def direct(self, artifact: Artifact) -> tuple[Dependency, ...]:
        return tuple(self.model(artifact).dependencies.values())
