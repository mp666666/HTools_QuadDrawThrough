# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 HTools contributors
"""Regression checks for tool handoff, partial symmetry and settings controls."""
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
try:
    from PySide6 import QtCore, QtWidgets, QtTest
    from shiboken6 import wrapInstance
except ImportError:
    from PySide2 import QtCore, QtWidgets, QtTest
    from shiboken2 import wrapInstance

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT)
OUTPUT=os.environ.get('HTOOLS_TEST_OUTPUT',os.path.join(ROOT,'tests','_output'))
if not os.path.isdir(OUTPUT):os.makedirs(OUTPUT)


def schedule():QtCore.QTimer.singleShot(5000,run)


def flush():
    QtWidgets.QApplication.processEvents()
    maya.utils.processIdleEvents()


def run():
    result={'ok':False,'checks':[],'ui_language':cmds.about(uiLanguage=True)}
    callbacks=[]
    try:
        from qd_through import interaction,ui,native
        from qd_through.geometry import Mesh
        from gui_smoke import mouse_move
        cmds.file(new=True,force=True)
        cmds.symmetricModelling(symmetry=False)
        cmds.softSelect(softSelectEnabled=False)
        high=cmds.polyPlane(n='regression_high',axis=(0,0,1),w=12,h=12,sx=8,sy=8,ch=False)[0]
        cmds.move(0,0,1,high)
        low=cmds.polyPlane(n='regression_low',axis=(0,0,1),w=8,h=8,sx=4,sy=4,ch=False)[0]
        cmds.move(0.6,0.2,0,low+'.vtx[13]',relative=True)
        cmds.makeLive(high);cmds.select(low)
        cmds.modelPanel('modelPanel4',e=True,camera='front')
        cmds.setAttr('frontShape.orthographicWidth',12)
        cmds.setFocus('modelPanel4')
        mel.eval('dR_quadDrawTool; nexOpt -e useAutoWeld 0;')
        window=ui.show();window.move(25,25)
        controller=interaction.enable(status=ui.report_status);ui.sync_state()
        cmds.refresh(force=True);flush()
        mesh=Mesh(low)
        view=omui.M3dView.getM3dViewFromModelPanel('modelPanel4')
        widget=wrapInstance(int(view.widget()),QtWidgets.QWidget)
        def pixel(point):
            x,y,shown=view.worldToView(point)
            assert shown
            return QtCore.QPoint(int(round(x*widget.width()/view.portWidth())),
                int(round((view.portHeight()-1-y)*widget.height()/view.portHeight())))
        def drag(start,end,expected):
            QtTest.QTest.mousePress(widget,QtCore.Qt.LeftButton,QtCore.Qt.NoModifier,start)
            assert controller.stroke is not None
            assert controller.stroke['seed']==expected
            mouse_move(widget,end,30)
            QtTest.QTest.mouseRelease(widget,QtCore.Qt.LeftButton,QtCore.Qt.NoModifier,end)
            assert controller.stroke is None
            flush()

        cmds.symmetricModelling(symmetry=True,about='world',axis='x',tolerance=0.01)
        before=mesh.points();start=pixel(before[13])
        drag(start,start+QtCore.QPoint(14,-5),13)
        assert (mesh.points()[13]-before[13]).length()>0.01
        assert (mesh.points()[11]-before[11]).length()<1e-6
        assert cmds.symmetricModelling(q=True,symmetry=True)
        cmds.undo();assert (mesh.points()[13]-before[13]).length()<1e-6
        result['checks'].append('Unpaired vertex drags on the picked side with symmetry still enabled and one undo')

        cmds.symmetricModelling(symmetry=False)
        assert window.pick.maximum()==300
        window.pick.setValue(300);assert controller.pick_radius==300
        window.pick.setValue(120)
        before=mesh.points();center=pixel(before[12]);next_point=pixel(before[11])
        offset=min(70,int(abs(next_point.x()-center.x())*0.4))
        assert offset>30,offset
        start=center+QtCore.QPoint(offset,0)
        drag(start,start+QtCore.QPoint(14,0),12)
        assert (mesh.points()[12]-before[12]).length()>0.01
        assert mesh.fn.numVertices==25
        cmds.undo();window.pick.setValue(12)
        result['checks'].append('Pick range accepts 300 px and a click beyond 30 px drags the existing vertex without creating a point')

        overlay=mel.eval('nexOpt -q overlayAppendMesh')
        events=[]
        callback=om.MEventMessage.addEventCallback('PostToolChanged',lambda *unused:events.append(cmds.currentCtx()))
        callbacks.append(callback)
        for selection in ('empty','components','hilite'):
            for cycle in range(8):
                cmds.select(low);cmds.hilite(low,unHilite=True)
                if not interaction.quad_active():mel.eval('dR_quadDrawTool;')
                cmds.select(clear=True)
                if selection=='components':cmds.select(low+'.vtx[12]')
                if selection=='hilite':cmds.hilite(low)
                before_events=len(events)
                mel.eval('dR_multiCutTool;');flush()
                assert 'multicut' in cmds.currentCtx().lower()
                assert native.context_mesh()==mesh.name,(selection,cycle,'cut')
                assert cmds.ls(sl=True) or cmds.ls(hilite=True)
                assert mel.eval('nexOpt -q overlayAppendMesh')==overlay
                mel.eval('dR_quadDrawTool;');flush()
                assert interaction.quad_active()
                assert native.quad_mesh()==mesh.name,(selection,cycle,'quad')
                assert len(events)-before_events==2,(selection,events[before_events:])
            result['checks'].append('Eight Quad Draw / Multi-Cut round trips preserve '+selection+' target, overlay option and exactly one switch per command')
        om.MMessage.removeCallback(callback);callbacks.remove(callback)

        cmds.select(clear=True)
        mel.eval('dR_multiCutTool;');flush()
        cmds.select(clear=True)
        mel.eval('nexCtx -e -appendMesh "";')
        assert native.context_mesh() is None
        event=interaction.QtGui.QMouseEvent(QtCore.QEvent.MouseButtonPress,
            QtCore.QPointF(200,200),QtCore.Qt.LeftButton,QtCore.Qt.LeftButton,QtCore.Qt.NoModifier)
        assert controller.eventFilter(widget,event) is False
        assert native.context_mesh()==mesh.name
        assert 'multicut' in cmds.currentCtx().lower() and controller.stroke is None
        result['checks'].append('A late native target reset is repaired before the first cut press without consuming or replaying it')
        mel.eval('dR_quadDrawTool;');flush()

        cmds.select(clear=True)
        mel.eval('dR_multiCutTool;')
        other=cmds.polyPlane(n='explicit_other',axis=(0,0,1),ch=False)[0]
        cmds.select(other)
        flush()
        assert cmds.ls(sl=True)==[other]
        result['checks'].append('Pending handoff does not override an explicit selection of another mesh')
        cmds.select(low);mel.eval('dR_quadDrawTool;');flush()

        window=ui.show();flush()
        assert window.windowFlags() & QtCore.Qt.WindowCloseButtonHint
        if sys.platform=='win32':
            import ctypes
            from ctypes import wintypes
            api=ctypes.windll.user32
            api.GetSystemMenu.argtypes=[wintypes.HWND,wintypes.BOOL]
            api.GetSystemMenu.restype=wintypes.HMENU
            api.GetMenuState.argtypes=[wintypes.HMENU,wintypes.UINT,wintypes.UINT]
            api.GetMenuState.restype=wintypes.UINT
            api.SendMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
            api.SendMessageW.restype=ctypes.c_ssize_t
            hwnd=int(window.winId())
            menu=api.GetSystemMenu(hwnd,False)
            state=api.GetMenuState(menu,0xF060,0)
            assert state!=0xFFFFFFFF and not state&3,state
            api.SendMessageW(hwnd,0x0112,0xF060,0)
            flush()
            assert not window.isVisible()
            result['checks'].append('Windows title-bar Close command is enabled and closes the settings window')
        else:
            window.close();assert not window.isVisible()
        assert interaction.ACTIVE is controller
        reopened=ui.show();assert reopened is window and window.isVisible()
        assert interaction.ACTIVE is controller
        result['checks'].append('Closing and reopening settings preserves helper state and saved controls')
        window.close();interaction.disable()
        result['ok']=True
    except Exception:result['error']=traceback.format_exc()
    finally:
        for callback in callbacks:om.MMessage.removeCallback(callback)
        year=int(cmds.about(apiVersion=True))//10000
        with io.open(os.path.join(OUTPUT,'regression_result_%s.json'%year),'w',encoding='utf-8') as stream:
            stream.write(json.dumps(result,ensure_ascii=False,indent=2))
        cmds.quit(force=True)
