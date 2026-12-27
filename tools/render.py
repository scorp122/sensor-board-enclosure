"""Render the pictures in images/ with VTK, which is installed with CadQuery."""

import runpy
from pathlib import Path

import vtk

ROOT = Path(__file__).resolve().parent.parent
MODEL = runpy.run_path(str(ROOT / "cad" / "model.py"))

BLUE = (0.22, 0.45, 0.70)
ORANGE = (0.93, 0.60, 0.22)
GREEN = (0.13, 0.50, 0.30)
SILVER = (0.75, 0.77, 0.80)
EDGE = (0.12, 0.16, 0.22)
FRONT = (90, -75, 55)
ABOVE = (75, -65, 95)


def to_polydata(part):
    vertices, triangles = part.val().tessellate(0.02, 0.1)
    points = vtk.vtkPoints()
    for v in vertices:
        points.InsertNextPoint(*v.toTuple())
    cells = vtk.vtkCellArray()
    for triangle in triangles:
        cells.InsertNextCell(3)
        for index in triangle:
            cells.InsertCellPoint(index)
    data = vtk.vtkPolyData()
    data.SetPoints(points)
    data.SetPolys(cells)
    clean = vtk.vtkCleanPolyData()
    clean.SetInputData(data)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(clean.GetOutputPort())
    normals.SetFeatureAngle(30)
    normals.Update()
    return normals.GetOutput()


def add_part(renderer, part, color, z):
    data = to_polydata(part)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(data)
    mapper.ScalarVisibilityOff()
    body = vtk.vtkActor()
    body.SetMapper(mapper)
    body.SetPosition(0, 0, z)
    body.GetProperty().SetColor(*color)
    body.GetProperty().SetAmbient(0.25)
    body.GetProperty().SetDiffuse(0.75)
    body.GetProperty().SetSpecular(0.15)
    renderer.AddActor(body)

    edges = vtk.vtkFeatureEdges()
    edges.SetInputData(data)
    edges.SetFeatureAngle(30)
    edges.ColoringOff()
    edge_mapper = vtk.vtkPolyDataMapper()
    edge_mapper.SetInputConnection(edges.GetOutputPort())
    edge_mapper.ScalarVisibilityOff()
    edge_mapper.SetResolveCoincidentTopologyToPolygonOffset()
    lines = vtk.vtkActor()
    lines.SetMapper(edge_mapper)
    lines.SetPosition(0, 0, z)
    lines.GetProperty().SetColor(*EDGE)
    lines.GetProperty().SetLineWidth(2)
    lines.GetProperty().LightingOff()
    renderer.AddActor(lines)


def render(filename, parts, camera_position, zoom):
    """parts is a list of (part, colour, height offset)."""
    renderer = vtk.vtkRenderer()
    renderer.GradientBackgroundOn()
    renderer.SetBackground(0.93, 0.95, 0.97)
    renderer.SetBackground2(1, 1, 1)
    for part, color, z in parts:
        add_part(renderer, part, color, z)

    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(8)
    window.SetSize(1600, 1000)
    window.AddRenderer(renderer)
    camera = renderer.GetActiveCamera()
    camera.SetPosition(*camera_position)
    camera.SetFocalPoint(0, 0, 0)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    renderer.ResetCamera()
    camera.Zoom(zoom)
    vtk.vtkLightKit().AddLightsToRenderer(renderer)
    window.Render()

    image = vtk.vtkWindowToImageFilter()
    image.SetInput(window)
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(ROOT / "images" / filename))
    writer.SetInputConnection(image.GetOutputPort())
    writer.Write()


def main():
    (ROOT / "images").mkdir(exist_ok=True)
    base, lid = MODEL["BASE"], MODEL["LID"]
    pcb = MODEL["make_pcb_dummies"]()["PCB"]
    pcb_edge = MODEL["PCB_L"] / 2
    usb = MODEL["x_block"](MODEL["USB_W"], MODEL["USB_H"], pcb_edge - 7.5, pcb_edge, 1.2)

    render("exploded.png", [(base, BLUE, 0), (pcb, GREEN, 14), (usb, SILVER, 14), (lid, ORANGE, 30)], FRONT, 1.0)
    render("closed.png", [(base, BLUE, 0), (lid, ORANGE, 0)], FRONT, 1.25)
    render("base.png", [(base, BLUE, 0)], ABOVE, 1.05)
    render("lid.png", [(MODEL["PARTS"]["lid"], ORANGE, 0)], ABOVE, 1.25)


if __name__ == "__main__":
    main()
