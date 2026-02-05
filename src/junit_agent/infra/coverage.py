import xml.etree.ElementTree as ET
from pathlib import Path


def extract_uncovered_methods(project_root: Path, class_name: str):
    report = project_root / "build/reports/jacoco/test/jacocoTestReport.xml"
    if not report.exists():
        return []

    tree = ET.parse(report)
    root = tree.getroot()
    uncovered = []

    for pkg in root.findall(".//package"):
        for cls in pkg.findall("class"):
            if not cls.attrib["name"].endswith(class_name):
                continue
            for m in cls.findall("method"):
                for c in m.findall("counter"):
                    if c.attrib["type"] == "INSTRUCTION" and int(c.attrib["missed"]) > 0:
                        uncovered.append(m.attrib["name"])

    return list(set(uncovered))
