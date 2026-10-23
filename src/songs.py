#-*- coding: utf-8 -*-
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
#
# This loads a list of files on the system and requests moode
# to play either the song or the directory.
#
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
import sys
from PySide6.QtCore import QDir, Qt, QObject, QEvent, QPointF
from PySide6.QtWidgets import (QApplication, QMainWindow,
                               QTreeView, QVBoxLayout, QHBoxLayout,QWidget,
                               QAbstractItemView, QMenu,QPushButton,
                               QFrame, QSlider)
from PySide6.QtGui import (QCursor,QAction)
from PySide6.QtGui import QStandardItemModel, QStandardItem

import os
import subprocess
import glob
from pathlib import Path
import getpass

from alert import AlertDialog
from buildTree import buildTree,createTree

if os.name == 'nt':
    from subprocess import CREATE_NO_WINDOW

# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
class DirectoryTreeApp(QMainWindow):

    def __init__(self):
        super().__init__()
        
        #result = self.cmdResult('ls','pi5.local')
        self.url  = 'moode.local'
        result = self.cmdProc(['ls','easystore'])

        self.model = buildTree("Song Selection",result)
        self.tree  = createTree(self.model,self)
        self.root = self.model.invisibleRootItem()
        self.setUpWindow()
        self.rightMouseSelect()
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # run a single mpc command
    def cmd(self,which):
        proc = f"mpc --quiet -h {self.url} {which}"
        try:
            if os.name == 'nt':
                subprocess.run(proc,creationflags=CREATE_NO_WINDOW,timeout = 3)
            else:
                subprocess.run(proc,shell=True,timeout = 3)
        except subprocess.TimeoutExpired:
            print(f"MPC Error, check URL:{self.url}")
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # run an mpc command and get something back
    #
    def cmdResult(self,which,url):
        import signal
        result = []
        proc = ["/usr/bin/mpc","-h",url,which]
        process = subprocess.Popen(proc, # shell=True,
                                   stdin=None,
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.wait(timeout=2)
            result=process.stdout.readlines()
        except: # subprocess.TimeoutExpired:
            print(f"Error In Communication, check URL:{url}")
            # self.label.setText(f"Error In Communication, check URL:{.url}")
            #os.kill(process.pid, signal.SIGTERM)

        # change from binary to text, remove the \n
        clean_list = [item.decode('utf-8').rstrip() for item in result]
        return clean_list # result

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def cmdResultList(self,proc):
        import signal
        result = []
        process = subprocess.Popen(proc, # shell=True,
                                   stdin=None,
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.wait(timeout=2)
            result=process.stdout.readlines()
        except: # subprocess.TimeoutExpired:
            print(f"Error In Communication, check URL")

        # change from binary to text, remove the \n
        clean_list = [item.decode('utf-8').rstrip() for item in result]
        return clean_list # result

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def cmdProc(self,proc_in):
        result = []
        proc = ['/usr/bin/mpc','-h',self.url] + proc_in
        process = subprocess.Popen(proc, # shell=True,
                                   stdin=None,
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        try:
            process.wait(timeout=2)
            result=process.stdout.readlines()
        except: # subprocess.TimeoutExpired:
            print(f"Error In Communication, check URL")

        # change from binary to text, remove the \n
        clean_list = [item.decode('utf-8').rstrip() for item in result]
        return clean_list


    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # transform from local path to raspberry pi path
    def fixPath(self,path):
        # replace Windows annoying back slashes
        p = path.replace("\\", "/")
        # replace local root with moode mounted root
        p2 = p.replace(self.model,self.mountName)
        return p2

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # add an action to a popup menu
    def addAction(self,name,popup,callback):
        a = QAction(name, self)
        popup.addAction(a)
        a.triggered.connect(callback)

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # add file or directory to playlist
    def add(self):

        return
    
        if self.selectedPath == '':
            print("no path")
            return

        path = self.selectedPath
        #
        # Add directory, I don't think we need to sort
        # the dir, adding the directory directly works.
        # If it needs sorted, this code will need to
        # be fixed because the directory returned by Path()
        # is NOT the mounted directory, but it returns the
        # the network name of the path.
        #
        if False: # os.path.isdir(path):
            # sort then add all files
            list = [str(child.resolve()) for child in Path.iterdir(Path(path))]
            list = sorted(list)
            for f in list:
                filename = self.fixPath(path)
                self.cmd(f"add \"{filename}\"")
        else:
            filename = self.fixPath(path)
            self.cmd(f"add \"{filename}\"")

        self.selectedPath = ''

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
            proc = ["/usr/bin/mpc","-h",self.url,'clear']
            self.cmdResultList(proc)
            proc = ["/usr/bin/mpc","-h",self.url,'add',text ]
            self.cmdResultList(proc)
            proc = ["/usr/bin/mpc","-h",self.url,'play']
            self.cmdResultList(proc)
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def cancel(self):
        pass
    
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

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def rightMouseSelect(self):
        # Enable custom context menus on the view
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        # Connect the right-click signal to your handler function
        self.tree.customContextMenuRequested.connect(self.handle_right_click)

    def handle_right_click(self, point):
        # Map the mouse coordinates to a specific model index
        index = self.tree.indexAt(point)
    
        if index.isValid():
            # Force select the row and update keyboard focus
            self.tree.setCurrentIndex(index)
        self.popupMenu(QCursor.pos())
        return
    
        # Optional: Construct and execute your right-click context menu
        menu = QMenu(treeView)
        action_edit = menu.addAction("Edit Row")
        action_delete = menu.addAction("Delete Row")
        
        # Display the menu right under the cursor position
        global_point = treeView.viewport().mapToGlobal(point)
        selected_action = menu.exec(global_point)
        
        if selected_action == action_delete:
            print(f"Deleting row: {index.row()}")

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

        self.frame2 = QFrame(self)
        hlayout = QHBoxLayout(self.frame2)
        self.addto = QPushButton(self)
        self.addto.setText("ADD")
        self.addto.clicked.connect(self.add)
        hlayout.addWidget(self.addto)
        self.clearaddto = QPushButton(self)
        self.clearaddto.setText("CLEAR/ADD/PLAY")
        self.clearaddto.clicked.connect(self.clearAdd)
        hlayout.addWidget(self.clearaddto)
        self.playlocal = QPushButton(self)
        self.playlocal.setText("PLAY LOCAL")
        self.playlocal.clicked.connect(self.player)
        hlayout.addWidget(self.playlocal)
        self.layout.addWidget(self.frame2)

        # volume slider
        self.frame3 = QFrame(self)
        hlayout = QHBoxLayout(self.frame3)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMaximum(100)
        self.slider.setTickPosition(QSlider.TicksBothSides)
        self.slider.setTickInterval(2)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(1)
        self.slider.valueChanged.connect(self.volume)
        hlayout.addWidget(self.slider)
        self.layout.addWidget(self.frame3)

        self.selectedPath = ''
        #self.treeView.setSelectionMode(QTreeView.SingleSelection)
        #self.treeView.setSelectionBehavior(QTreeView.SelectRows)
        self.tree.clicked.connect(self.select)
        self.layout.addWidget(self.tree)
        self.tree.setColumnWidth(0,600)

        self.getVolume()

        self.show()

    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    def getVolume(self):
        result = self.cmdResult('',self.url)
        if len(result) == 0:
            return
        out = str(result[len(result)-1])
        if 'ERROR' in out:
            return
        out = out[2:]           # remove b", whatever that is
        tokens = out.split()
        out = tokens[1]         # should be volume number
        out = out[:-1]          # remove the %
        self.slider.setValue(int(out))

    def volume(self):
        self.cmd(f'vol {self.slider.value()}')
        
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
        proc = ["/usr/bin/mpc","-h",self.url,'ls',text]
        
        result = self.cmdResultList(proc)
        
        # check for expansion, if none, we have a song
        if len(result) == 1:
            if text == result[0]: # its a song
                proc = ["/usr/bin/mpc","-h",self.url,'clear']
                self.cmdResultList(proc)
                proc = ["/usr/bin/mpc","-h",self.url,'add',text ]
                self.cmdResultList(proc)
                proc = ["/usr/bin/mpc","-h",self.url,'play']
                self.cmdResultList(proc)

                return
        
        parent_item = self.model.itemFromIndex(index)
        for name in result:
            parent_item.appendRow(QStandardItem(name))
        self.tree.expand(index)
        
    # ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    # play a file here
    def player(self):
        if self.selectedPath == '': return
        path = self.selectedPath
        if os.path.isdir(path): # only files play for now
            return
        filename = self.fixPath(path)
        filename = filename.replace(self.mountName,self.model)
        if os.name == 'nt':
            import subprocess
            subprocess.Popen(["pythonw","player.py",filename])
        else:                   # linux
            subprocess.Popen(["python3","player.py",filename])
        
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
def showAlert(window):
    python = 'python3'
    if os.name == 'nt':
        python = 'pythonw'
    try:
        process = subprocess.Popen([python, 'alert.py',f"url:{window.url}, {window.root} used to select file names"])
    except:
        pass
    
# ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DirectoryTreeApp()
    sys.exit(app.exec())
    main()

