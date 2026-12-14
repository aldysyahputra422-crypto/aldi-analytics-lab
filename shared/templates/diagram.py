"""Minimal draw.io primitives. Export the three pages with draw.io desktop."""
import xml.etree.ElementTree as ET


class Page:
    def __init__(self, book, label, title, subtitle):
        graph = ET.SubElement(ET.SubElement(book, "diagram", name=label),
                              "mxGraphModel", grid="0", pageWidth="1200", pageHeight="620")
        self.root = ET.SubElement(graph, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.box("title", title, 10, 10, 1160, 65, "#172F46", "#FFFFFF", 28)
        self.box("subtitle", subtitle, 10, 75, 1160, 55, "#ECF4F6", "#172F46", 17)

    def box(self, key, text, x, y, w, h, fill="#ECF4F6", ink="#172F46", size=18):
        style = (f"rounded=0;whiteSpace=wrap;align=left;spacingLeft=16;verticalAlign=middle;"
                 f"fontFamily=Arial;fontSize={size};fontColor={ink};fillColor={fill};strokeColor=none;")
        cell = ET.SubElement(self.root, "mxCell", id=key, parent="1", vertex="1", value=text, style=style)
        ET.SubElement(cell, "mxGeometry", {"as":"geometry", "x":str(x), "y":str(y),
                                          "width":str(w), "height":str(h)})

    def edge(self, source, target, relation=False):
        arrows = "startArrow=ERmandOne;endArrow=ERzeroToMany" if relation else "endArrow=block"
        ET.SubElement(ET.SubElement(self.root, "mxCell", id=source+"-"+target, edge="1",
                      parent="1", source=source, target=target,
                      style=f"edgeStyle=orthogonalEdgeStyle;{arrows};strokeColor=#096C69;strokeWidth=2;"),
                      "mxGeometry", {"relative":"1", "as":"geometry"})
