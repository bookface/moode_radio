#-*- coding: utf-8 -*-
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
#
# This loads a list of files from moode.local and requests moode
# to play either the song or the directory.
#
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
import sys
from PySide6.QtCore import QDir, Qt, QObject, QEvent, QPointF
from PySide6.QtWidgets import (QApplication, QMainWindow,
                               QTreeView, QVBoxLayout, QHBoxLayout,QWidget,
                               QAbstractItemView, QMenu,QPushButton,
                               QFrame, QSlider, QLabel)
from PySide6.QtGui import (QCursor,QAction)
from PySide6.QtGui import QStandardItemModel, QStandardItem

import os
import subprocess
import glob
from pathlib import Path
import getpass

from alert import AlertDialog
from buildTree import buildTree,createTree

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
# set the root of the music directory on moode.local
#
# This uses the mpc "ls" command to get a list of music files.
# It lists the files in the mpc music directory, set via the moode library
# configuration. This is not a file system 'ls' command.

ROOT_DIR='readyshare'

# set the MPC program. On Windows it will have to be manually installed
# someplace.

MPC = '/usr/bin/mpc'
if os.name == 'nt':
    from subprocess import CREATE_NO_WINDOW
    MPC = mpc

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
class DirectoryTreeApp(QMainWindow):

    def __init__(self):
        super().__init__()
        
        self.url  = 'moode.local'
        result = self.cmdProcPlus(['ls',ROOT_DIR])

        self.model = buildTree("Song Selection. Use Left Mouse To Select. Use Right Mouse to Play",result)
        self.tree  = createTree(self.model,self)
        self.root = self.model.invisibleRootItem()
        self.setUpWindow()
        self.rightMouseSelect()
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # run a single mpc command
    def cmd(self,which):
        proc = f"{MPC} --quiet -h {self.url} {which}"
        try:
            if os.name == 'nt':
                subprocess.run(proc,creationflags=CREATE_NO_WINDOW,timeout = 3)
            else:
                subprocess.run(proc,shell=True,timeout = 3)
        except subprocess.TimeoutExpired:
            self.showAlert(f"MPC Error, check URL:{self.url}")
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # process the list (proc)
    def cmdProc(self,proc):
        result = []
        process = subprocess.Popen(proc, # shell=True,
                                   stdin=None,
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.wait(timeout=2)
            result=process.stdout.readlines()
        except: # subprocess.TimeoutExpired:
            self.showAlert(f"Error In Communication, check URL")

        # change from binary to text, remove the \n
        clean_list = [item.decode('utf-8').rstrip() for item in result]
        return clean_list

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # combine two lists for a command
    def cmdProcPlus(self,proc_in):
        result = []
        proc = [MPC,'-h',self.url] + proc_in
        process = subprocess.Popen(proc, # shell=True,
                                   stdin=None,
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.wait(timeout=2)
            result=process.stdout.readlines()
        except: # subprocess.TimeoutExpired:
            self.showAlert(f"Error In Communication, check URL")

        # change from binary to text, remove the \n
        clean_list = [item.decode('utf-8').rstrip() for item in result]
        return clean_list

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # add an action to a popup menu
    def addAction(self,name,popup,callback):
        a = QAction(name, self)
        popup.addAction(a)
        a.triggered.connect(callback)

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # toggle play/pause
    def play(self):
        self.cmd('toggle')
        return

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # clear playlist and add directory or song
    def clearAdd(self):
        index = self.tree.currentIndex()
        if index.isValid():
            text = self.tree.model().data(index)
            proc = ['clear']
            self.cmdProcPlus(proc)
            proc = ['add',text ]
            self.cmdProcPlus(proc)
            proc = ['play']
            self.cmdProcPlus(proc)
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def previous(self):
        self.cmd('prev')

    def nextsong(self):
        self.cmd('next')

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # popup menu / right mouse
    def popupMenu(self,point):
        popup = QMenu(self)
        self.addAction('Play',popup,self.clearAdd)
        self.addAction('Cancel',popup,self.cancel)
        popup.exec(point)

    def cancel(self):
        pass
    
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def rightMouseSelect(self):
        # Enable custom context menus on the view
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        # Connect the right-click signal to your handler function
        self.tree.customContextMenuRequested.connect(self.handle_right_click)

    def handle_right_click(self, point):
        index = self.tree.indexAt(point)
        if index.isValid():
            self.tree.setCurrentIndex(index)
            self.popupMenu(QCursor.pos())

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def setUpWindow(self):

        self.setWindowTitle("Music Selector")
        self.setGeometry(100, 100, 800, 1000)

        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.frame = QFrame(self)
        hlayout = QHBoxLayout(self.frame)
        self.pb = QPushButton(self)
        self.pb.setText("PLAY / PAUSE")
        self.pb.clicked.connect(self.play)
        hlayout.addWidget(self.pb)
        self.prev = QPushButton(self)
        self.prev.setText("PREV")
        self.prev.clicked.connect(self.previous)
        hlayout.addWidget(self.prev)

        self.next = QPushButton(self)
        self.next.setText("NEXT")
        self.next.clicked.connect(self.nextsong)
        hlayout.addWidget(self.next)

        self.layout.addWidget(self.frame)

        # volume slider
        self.frame3 = QFrame(self)
        hlayout = QHBoxLayout(self.frame3)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMaximum(100)
        self.slider.setTickPosition(QSlider.TicksBothSides)
        self.slider.setTickInterval(2)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(10)
        self.slider.valueChanged.connect(self.setVolume)
        self.sliderLabel = QLabel(self)
        self.sliderLabel.setText("00")
        self.slider.setValue(self.getVolume())
        hlayout.addWidget(self.slider)
        hlayout.addWidget(self.sliderLabel)
        
        self.layout.addWidget(self.frame3)

        self.selectedPath = ''
        #self.treeView.setSelectionMode(QTreeView.SingleSelection)
        #self.treeView.setSelectionBehavior(QTreeView.SelectRows)
        self.tree.clicked.connect(self.select)
        self.layout.addWidget(self.tree)
        self.tree.setColumnWidth(0,600)

        self.show()

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def getVolume(self):
        data = self.rest('get_volume')
        if data != None:
            self.sliderLabel.setText(str(data))
            return int(data)

    def setVolume(self,value):
        self.rest(f"set_volume {value}")
        self.sliderLabel.setText(str(value))
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def select(self, index):

        if not index.isValid():
            QMessageBox.information(
                self, "Select Entry",
                "Select a tree entry first."
            )
            return

        isEmpty = self.tree.model().rowCount(index) == 0
        if not isEmpty:
            return
        
        text = self.model.itemFromIndex(index).text()
        proc = [MPC,"-h",self.url,'ls',text]
        
        result = self.cmdProc(proc)
        # check for expansion, if none, we have a song
        if len(result) == 1:
            return
            # nah, this used to play the song, but
            # now we only play with right mouse
            if text == result[0]: # its a song
                proc = [MPC,"-h",self.url,'clear']
                self.cmdProc(proc)
                proc = [MPC,"-h",self.url,'add',text ]
                self.cmdProc(proc)
                proc = [MPC,"-h",self.url,'play']
                self.cmdProc(proc)
                return

        parent_item = self.model.itemFromIndex(index)
        for name in result:
            parent_item.appendRow(QStandardItem(name))
        self.tree.expand(index)
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # REST API
    # Not every command returns a json array. Some (like set_volume) will
    # just return an integer value, you have to test each command
    #
    def rest(self,cmd):
        try:
            import urllib.request
        except ImportError:
            self.showAlert("urllib does not exist")
            return None

        try:
            import json
        except ImportError:
            self.showAlert("json library does not exist")
            return None
        params = {
            "cmd": cmd
        }
        query = urllib.parse.urlencode(params)
        url = f"http://moode/command/?{query}"
        try:
            # Open the URL and fetch the raw data
            with urllib.request.urlopen(url) as response:
                # Read the raw bytes and decode them into a string
                json_string = response.read().decode("utf-8")
                # Responses are not all json arrays.
                # If json_string is in fact a json array, then
                # call json_parse() to retrieve the values
                #print("command:",cmd,"return value:",json_string)
                return json_string
        except Exception as e:
            self.showAlert(f"An error occurred with REST api: {e}")
            return None
        
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def showAlert(self,msg):
        python = 'python3'
        if os.name == 'nt':
            python = 'pythonw'
        try:
            process = subprocess.Popen([python,
                                        'alert.py',
                                        msg])
        except:
            pass
    
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DirectoryTreeApp()
    sys.exit(app.exec())
    main()

