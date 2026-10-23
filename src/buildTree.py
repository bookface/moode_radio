import sys
import os

from PySide6.QtWidgets import QTreeView
from PySide6.QtGui import QStandardItemModel, QStandardItem

def buildTree(title,paths):
    model = QStandardItemModel()
    model.setHorizontalHeaderLabels([title])
    root_node = model.invisibleRootItem()
    for path in paths:
        item = QStandardItem(path)
        root_node.appendRow(item)
        
    return model

def createTree(model,parent = None):
    tree_view = QTreeView(parent)
    tree_view.setModel(model)
    tree_view.show()
    return tree_view

