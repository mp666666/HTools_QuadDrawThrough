# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 HTools contributors
"""Check the native Multi-Cut command used by Quad Draw and the rendered viewport."""
from __future__ import division, unicode_literals
import io
import json
import os
import sys
import traceback
from maya import cmds, mel
import maya.utils
import maya.api.OpenMaya as om
import maya.api.OpenMayaUI as omui

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from qd_through import interaction, native
from qd_through.compat import QtCore, QtGui, QtWidgets, wrapInstance
from qd_through.geometry import Mesh
from gui_smoke import QtTest, qwait

OUTPUT = os.environ['HTOOLS_TEST_OUTPUT']
Qt = QtCore.Qt


def schedule():
    QtCore.QTimer.singleShot(5500, run)


def settle():
    QtWidgets.QApplication.processEvents()
    maya.utils.processIdleEvents()
    cmds.refresh(force=True)


def pixel(view, widget, x, y):
    u, v, shown = view.worldToView(om.MPoint(x, y, 0))
    assert shown
    return QtCore.QPoint(int(round(u * widget.width() / view.portWidth())),
                         int(round((view.portHeight() - 1 - v) * widget.height() / view.portHeight())))


def colors(view):
    # refresh saves the actual VP2 frame, unlike querying the overlay preference.
    path = os.path.join(OUTPUT, 'multi_cut_view.png').replace('\\', '/')
    if os.path.isfile(path):
        os.remove(path)
    cmds.refresh(currentView=True, force=True, filename=path, fileExtension='png')
    img = QtGui.QImage(path)
    assert not img.isNull(), path
    result = []
    for x, y in ((0.47, 0.36), (2.52, 1.35), (3.83, 0.34)):
        u, v, shown = view.worldToView(om.MPoint(x, y, 0))
        assert shown, (x, y, u, v, view.portWidth(), view.portHeight(), cmds.modelPanel('modelPanel4', query=True, camera=True))
        color = img.pixelColor(int(u * img.width() / view.portWidth()),
                               int((view.portHeight() - 1 - v) * img.height() / view.portHeight()))
        result.append((color.red(), color.green(), color.blue()))
    return result


def difference(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def move_mouse(widget, point):
    screen = widget.mapToGlobal(point)
    QtGui.QCursor.setPos(screen)
    move = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(point),
                             QtCore.QPointF(screen), Qt.NoButton, Qt.NoButton, Qt.NoModifier)
    QtWidgets.QApplication.sendEvent(widget, move)


def cut_face(view, widget):
    # The endpoints lie on adjacent edges of one face on the left-hand side.
    for x, y in ((-2.15, -1), (-1, 0.28)):
        pos = pixel(view, widget, x, y)
        move_mouse(widget, pos)
        qwait(100)
        QtTest.QTest.mousePress(widget, Qt.LeftButton, Qt.NoModifier, pos, 40)
        QtTest.QTest.mouseRelease(widget, Qt.LeftButton, Qt.NoModifier, pos, 30)
        qwait(100)
    QtTest.QTest.keyClick(widget, Qt.Key_Return)
    qwait(120)
    settle()


def run():
    report = {'ok': False, 'checks': [], 'ui_language': cmds.about(uiLanguage=True)}
    callback = None
    try:
        # The isolated launcher starts Maya without autoloaded plug-ins.
        if not mel.eval('exists nexOpt'):
            cmds.loadPlugin('modelingToolkit', quiet=True)
        cmds.file(new=True, force=True)
        qwait(500)
        settle()
        low = cmds.polyPlane(n='cut_low', axis=(0, 0, 1), w=6, h=6, sx=3, sy=3, ch=False)[0]
        high = cmds.polyPlane(n='cut_reference', axis=(0, 0, 1), w=9, h=8, sx=6, sy=6, ch=False)[0]
        cmds.move(0, 0, 0.3, high)
        cmds.makeLive(high)
        cmds.symmetricModelling(symmetry=True, about='object', axis='x')
        cmds.softSelect(softSelectEnabled=False)
        panel = 'modelPanel4'
        # Lay out the model panel before reading view matrices in 2018.
        mel.eval('setNamedPanelLayout "Single Perspective View";')
        cmds.modelPanel(panel, edit=True, camera='front')
        cmds.modelEditor(panel, edit=True, displayAppearance='smoothShaded', grid=False)
        cmds.setAttr('frontShape.orthographicWidth', 12)
        cmds.setFocus(panel)
        view = omui.M3dView.getM3dViewFromModelPanel(panel)
        widget = wrapInstance(int(view.widget()), QtWidgets.QWidget)
        # A hidden or minimized model panel has no VP2 framebuffer on Maya 2018.
        main = widget.window()
        if main.isMinimized() or not main.isVisible():
            main.setAttribute(Qt.WA_ShowWithoutActivating, True)
            main.showNormal()
        qwait(450)
        settle()
        low_mesh, high_mesh = Mesh(low), Mesh(high)
        interaction.enable()
        cmds.select(low, replace=True)
        mel.eval('nexOpt -e overlayAppendMesh 1; dR_quadDrawTool;')
        qwait(450)
        settle()
        quad_context = cmds.currentCtx()
        assert native.quad_mesh() == low_mesh.name
        assert cmds.ls(live=True, long=True)
        expected = colors(view)
        assert difference(expected[0], expected[2]) > 24, ('fixture overlay', expected)

        def check_overlay(label):
            actual = colors(view)
            assert all(difference(a, b) <= 8 for a, b in zip(actual, expected)), (label, actual, expected)
            assert native.context_mesh() == low_mesh.name, (label, native.context_mesh())

        cmds.select(clear=True)
        settle()
        transitions = []
        callback = om.MEventMessage.addEventCallback('PostToolChanged', lambda *args: transitions.append(cmds.currentCtx()))
        # This is the command assigned to the north item in Maya's Quad Draw menu.
        mel.eval('dR_multiCutTool;')
        qwait(180)
        settle()
        assert 'multicut' in cmds.currentCtx().lower()
        assert len(transitions) == 1, transitions
        cut_context = cmds.currentCtx()
        check_overlay('marking menu')
        report['checks'].append('The native marking-menu command enters Multi-Cut once with the overlay visible')
        low_before = (low_mesh.fn.numVertices, low_mesh.fn.numPolygons)
        high_before = (high_mesh.fn.numVertices, high_mesh.fn.numPolygons)
        cut_face(view, widget)
        low_after = (low_mesh.fn.numVertices, low_mesh.fn.numPolygons)
        assert low_after == (low_before[0] + 4, low_before[1] + 2), (low_before, low_after)
        assert cmds.symmetricModelling(query=True, symmetry=True)
        assert (high_mesh.fn.numVertices, high_mesh.fn.numPolygons) == high_before
        assert len(transitions) == 1 and 'multicut' in cmds.currentCtx().lower(), transitions
        check_overlay('committed cut')
        report['checks'].append('Two viewport clicks and Enter split a low-poly face behind the high mesh and retain the overlay')
        report['counts'] = [low_before, low_after, high_before]
        mel.eval('dR_quadDrawTool;')
        settle()
        assert interaction.quad_active() and native.quad_mesh() == low_mesh.name, (cmds.currentCtx(), native.quad_mesh())
        report['checks'].append('Returning to Quad Draw keeps the same editable mesh')

        for state in ('empty', 'component', 'reference', 'mixed'):
            cmds.select(low, replace=True)
            if cmds.currentCtx() != quad_context:
                cmds.setToolTo(quad_context)
            settle()
            if state == 'empty':
                cmds.select(clear=True)
            elif state == 'component':
                cmds.select(low + '.vtx[4]')
            elif state == 'reference':
                cmds.select(high)
            else:
                cmds.select([high, low])
            assert cmds.ls(live=True, long=True), ('Live reference missing before Multi-Cut', state)
            cmds.setToolTo(cut_context)
            settle()
            check_overlay(state)
        report['checks'].append('Rendered low-only overlay matches native Quad Draw for empty, component, Live-only and mixed selection')

        cmds.select(low, replace=True)
        cmds.setToolTo(quad_context)
        settle()
        cmds.select(low + '.vtx[1]')
        previous = cmds.ls(sl=True, long=True)
        cmds.setToolTo('selectSuperContext')
        settle()
        assert cmds.ls(sl=True, long=True) == previous, cmds.ls(sl=True, long=True)
        report['checks'].append('Switching to Select preserves the component selection')
        for mesh in (low_mesh, high_mesh):
            if cmds.attributeQuery('alwaysDrawOnTop', node=mesh.name, exists=True):
                assert not cmds.getAttr(mesh.name + '.alwaysDrawOnTop')
        assert cmds.ls(live=True, long=True)
        report['ok'] = True
    except Exception:
        report['error'] = traceback.format_exc()
    finally:
        if callback is not None:
            om.MMessage.removeCallback(callback)
        interaction.disable()
        year = int(cmds.about(apiVersion=True)) // 10000
        with io.open(os.path.join(OUTPUT, 'multicut_result_%s.json' % year), 'w', encoding='utf-8') as stream:
            stream.write(json.dumps(report, ensure_ascii=False, indent=2))
        cmds.quit(force=True)
