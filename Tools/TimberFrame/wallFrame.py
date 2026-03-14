"""
Wall Frame Generator — FreeCAD tool for generating timber-framed wall panels.

Creates a complete wall frame with sole plate, top plate, studs at regular
spacing, and optional window opening (king studs, header, sill, cripples).
All dimensions in mm. Uses lumberLibrary for standard sizes.

Follows the same Qt GUI patterns as magicDowels.py and magicStart.py.
"""

import FreeCAD, FreeCADGui
from PySide import QtGui, QtCore
import os, sys

# ensure TimberFrame package is importable
sys.path.insert(0, os.path.dirname(__file__))

from lumberLibrary import LUMBER_SIZES, get_lumber

translate = FreeCAD.Qt.translate

# ############################################################################
# Global defaults
# ############################################################################

gDefaults = {
	"wallLength": 3000,        # mm
	"wallHeight": 2400,        # mm
	"studSpacing": 600,        # mm (400 or 600 typical)
	"lumberSize": "45x145",    # default metric lumber
	"timberClass": "C24",
	"windowEnabled": False,
	"windowWidth": 900,        # mm
	"windowHeight": 1200,      # mm
	"windowSillHeight": 900,   # mm (from floor to bottom of window)
}

# lumber sizes available in the combo box (metric first, then imperial)
gLumberOptions = [
	"45x90", "45x120", "45x145", "45x170", "45x195", "45x220",
	"60x120", "60x160", "80x160", "80x200",
	"100x100", "120x120", "140x140", "160x160",
	"2x4", "2x6", "2x8", "2x10",
]


# ############################################################################
# Helper: create a Part::Box with custom properties
# ############################################################################

def createTimberMember(doc, label, length, width, height, x, y, z,
                       memberType="stud", timberClass="C24"):
	"""Create a Part::Box representing a timber member.

	Args:
		doc: FreeCAD active document.
		label: Object label.
		length: Size along X axis (mm).
		width: Size along Y axis (mm).
		height: Size along Z axis (mm).
		x, y, z: Placement origin.
		memberType: 'stud', 'plate', 'header', 'sill', 'cripple', 'king_stud'.
		timberClass: EN 338 strength class string.

	Returns:
		The created FreeCAD Part::Box object.
	"""
	obj = doc.addObject("Part::Box", label)
	obj.Label = label
	obj.Length = length
	obj.Width = width
	obj.Height = height
	obj.Placement = FreeCAD.Placement(
		FreeCAD.Vector(x, y, z),
		FreeCAD.Rotation(0, 0, 0)
	)

	# custom properties
	obj.addProperty("App::PropertyString", "TimberClass", "Timber",
	                "EN 338 timber strength class")
	obj.TimberClass = timberClass

	obj.addProperty("App::PropertyString", "MemberType", "Timber",
	                "Structural member type")
	obj.MemberType = memberType

	return obj


# ############################################################################
# Wall frame generation logic
# ############################################################################

def generateWallFrame(
	doc,
	wallLength,
	wallHeight,
	studSpacing,
	lumberName,
	timberClass,
	windowEnabled,
	windowWidth,
	windowHeight,
	windowSillHeight,
):
	"""Generate a complete wall frame and return list of created objects.

	The wall is built in the XZ plane:
	- X axis = wall length
	- Y axis = lumber depth (thickness of wall)
	- Z axis = wall height

	Plates run along X (full wall length).
	Studs run along Z (between plates).
	"""
	lumber = get_lumber(lumberName)
	if lumber is None:
		FreeCAD.Console.PrintError("Unknown lumber size: " + lumberName + "\n")
		return []

	# lumber cross-section: width is the narrow face, height is the tall face
	# For studs: narrow face along Y (wall thickness), tall face along X
	# For plates: narrow face along Z (plate height), tall face along Y (depth)
	lw = lumber["actual_width"]   # narrow dimension (e.g. 45)
	lh = lumber["actual_height"]  # tall dimension (e.g. 145)

	# Plate dimensions: runs along X, depth along Y, narrow face is plate height
	plateLength = wallLength
	plateDepth = lh   # depth of wall
	plateHeight = lw  # thickness of plate

	# Stud dimensions: narrow face along Y (depth), tall face along X (width visible)
	# studs stand vertical along Z
	studWidth = lw    # along X
	studDepth = lh    # along Y
	studHeight = wallHeight - 2 * plateHeight  # between sole and top plate

	objects = []
	counter = 1

	def makeLabel(prefix):
		nonlocal counter
		label = prefix + "_" + str(counter).zfill(3)
		counter += 1
		return label

	# --- Sole plate (bottom) ---
	obj = createTimberMember(
		doc, makeLabel("SolePlate"),
		plateLength, plateDepth, plateHeight,
		0, 0, 0,
		memberType="plate", timberClass=timberClass,
	)
	objects.append(obj)

	# --- Top plate ---
	obj = createTimberMember(
		doc, makeLabel("TopPlate"),
		plateLength, plateDepth, plateHeight,
		0, 0, wallHeight - plateHeight,
		memberType="plate", timberClass=timberClass,
	)
	objects.append(obj)

	# --- Studs ---
	studBaseZ = plateHeight  # studs sit on top of sole plate

	# Calculate stud positions along X
	# First stud at x=0, last stud at x=wallLength-studWidth
	# Intermediate studs at regular spacing
	studPositions = [0]
	x = studSpacing
	while x < wallLength - studWidth:
		studPositions.append(x)
		x += studSpacing
	# End stud
	if wallLength - studWidth not in studPositions and wallLength > studWidth:
		studPositions.append(wallLength - studWidth)

	# Window opening parameters
	winStudPositions = set()  # X positions of studs to skip (replaced by window framing)
	kingStudXLeft = None
	kingStudXRight = None

	if windowEnabled and windowWidth > 0 and windowHeight > 0:
		# Center the window in the wall
		winCenterX = wallLength / 2.0
		winLeft = winCenterX - windowWidth / 2.0
		winRight = winCenterX + windowWidth / 2.0
		winBottomZ = windowSillHeight + plateHeight  # sill relative to stud zone
		winTopZ = winBottomZ + windowHeight

		# Clamp window within wall
		winLeft = max(studWidth, winLeft)
		winRight = min(wallLength - studWidth, winRight)

		# Find king stud positions (just outside window opening)
		kingStudXLeft = winLeft - studWidth
		kingStudXRight = winRight

		# Mark regular studs that fall inside the window zone for removal
		for sp in studPositions:
			if kingStudXLeft < sp < kingStudXRight:
				winStudPositions.add(sp)

	# Place regular studs (skip those in window zone)
	for sp in studPositions:
		if sp in winStudPositions:
			continue
		obj = createTimberMember(
			doc, makeLabel("Stud"),
			studWidth, studDepth, studHeight,
			sp, 0, studBaseZ,
			memberType="stud", timberClass=timberClass,
		)
		objects.append(obj)

	# --- Window framing ---
	if windowEnabled and kingStudXLeft is not None:
		winLeft = kingStudXLeft + studWidth
		winRight = kingStudXRight

		winBottomZ = windowSillHeight + plateHeight
		winTopZ = winBottomZ + windowHeight

		# Clamp
		winBottomZ = max(studBaseZ, winBottomZ)
		winTopZ = min(studBaseZ + studHeight, winTopZ)

		headerWidth = winRight - winLeft  # horizontal span between king studs

		# King stud left (full height)
		obj = createTimberMember(
			doc, makeLabel("KingStud"),
			studWidth, studDepth, studHeight,
			kingStudXLeft, 0, studBaseZ,
			memberType="king_stud", timberClass=timberClass,
		)
		objects.append(obj)

		# King stud right (full height)
		obj = createTimberMember(
			doc, makeLabel("KingStud"),
			studWidth, studDepth, studHeight,
			kingStudXRight, 0, studBaseZ,
			memberType="king_stud", timberClass=timberClass,
		)
		objects.append(obj)

		# Header (horizontal, sits on top of window opening)
		obj = createTimberMember(
			doc, makeLabel("Header"),
			headerWidth, studDepth, studWidth,
			winLeft, 0, winTopZ,
			memberType="header", timberClass=timberClass,
		)
		objects.append(obj)

		# Sill (horizontal, at bottom of window opening)
		obj = createTimberMember(
			doc, makeLabel("Sill"),
			headerWidth, studDepth, studWidth,
			winLeft, 0, winBottomZ - studWidth,
			memberType="sill", timberClass=timberClass,
		)
		objects.append(obj)

		# Cripple studs below sill
		crippleHeight = (winBottomZ - studWidth) - studBaseZ
		if crippleHeight > 0:
			cx = winLeft
			while cx < winRight - studWidth:
				obj = createTimberMember(
					doc, makeLabel("Cripple"),
					studWidth, studDepth, crippleHeight,
					cx, 0, studBaseZ,
					memberType="cripple", timberClass=timberClass,
				)
				objects.append(obj)
				cx += studSpacing

		# Cripple studs above header
		crippleTopBase = winTopZ + studWidth
		crippleTopHeight = (studBaseZ + studHeight) - crippleTopBase
		if crippleTopHeight > 0:
			cx = winLeft
			while cx < winRight - studWidth:
				obj = createTimberMember(
					doc, makeLabel("Cripple"),
					studWidth, studDepth, crippleTopHeight,
					cx, 0, crippleTopBase,
					memberType="cripple", timberClass=timberClass,
				)
				objects.append(obj)
				cx += studSpacing

	return objects


# ############################################################################
# Qt Main
# ############################################################################

userCancelled = "Cancelled"
userOK = "OK"


def showQtGUI():

	class QtMainClass(QtGui.QDialog):

		# ############################################################################
		# globals
		# ############################################################################

		toolSW = 380
		toolSH = 520

		# ############################################################################
		# init
		# ############################################################################

		def __init__(self):
			super(QtMainClass, self).__init__()
			self.initUI()

		def initUI(self):

			# ############################################################################
			# main window
			# ############################################################################

			self.result = userCancelled
			self.setWindowTitle(translate('wallFrame', 'Wall Frame Generator'))
			self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
			self.setMinimumSize(self.toolSW, self.toolSH)

			# ############################################################################
			# Wall dimensions
			# ############################################################################

			row = 0
			tfsize = 120

			self.wallGrid = QtGui.QGridLayout()

			# wall length
			self.wlL = QtGui.QLabel(translate('wallFrame', 'Wall length (mm):'), self)
			self.wlE = QtGui.QLineEdit(self)
			self.wlE.setText(str(gDefaults["wallLength"]))
			self.wlE.setFixedWidth(tfsize)
			self.wallGrid.addWidget(self.wlL, row, 0)
			self.wallGrid.addWidget(self.wlE, row, 1)
			row += 1

			# wall height
			self.whL = QtGui.QLabel(translate('wallFrame', 'Wall height (mm):'), self)
			self.whE = QtGui.QLineEdit(self)
			self.whE.setText(str(gDefaults["wallHeight"]))
			self.whE.setFixedWidth(tfsize)
			self.wallGrid.addWidget(self.whL, row, 0)
			self.wallGrid.addWidget(self.whE, row, 1)
			row += 1

			# stud spacing
			self.ssL = QtGui.QLabel(translate('wallFrame', 'Stud spacing (mm):'), self)
			self.ssCombo = QtGui.QComboBox(self)
			self.ssCombo.addItems(["400", "600"])
			self.ssCombo.setCurrentIndex(1)  # default 600
			self.ssCombo.setFixedWidth(tfsize)
			self.wallGrid.addWidget(self.ssL, row, 0)
			self.wallGrid.addWidget(self.ssCombo, row, 1)
			row += 1

			# lumber size
			self.lsL = QtGui.QLabel(translate('wallFrame', 'Lumber size:'), self)
			self.lsCombo = QtGui.QComboBox(self)
			self.lsCombo.addItems(gLumberOptions)
			defaultIdx = gLumberOptions.index(gDefaults["lumberSize"]) if gDefaults["lumberSize"] in gLumberOptions else 0
			self.lsCombo.setCurrentIndex(defaultIdx)
			self.lsCombo.setFixedWidth(tfsize)
			self.wallGrid.addWidget(self.lsL, row, 0)
			self.wallGrid.addWidget(self.lsCombo, row, 1)
			row += 1

			# timber class
			self.tcL = QtGui.QLabel(translate('wallFrame', 'Timber class:'), self)
			self.tcCombo = QtGui.QComboBox(self)
			self.tcCombo.addItems(["C14", "C16", "C18", "C20", "C22", "C24", "C27", "C30", "C35", "C40"])
			self.tcCombo.setCurrentIndex(5)  # C24
			self.tcCombo.setFixedWidth(tfsize)
			self.wallGrid.addWidget(self.tcL, row, 0)
			self.wallGrid.addWidget(self.tcCombo, row, 1)
			row += 1

			self.groupWall = QtGui.QGroupBox(translate('wallFrame', 'Wall dimensions'), self)
			self.groupWall.setLayout(self.wallGrid)

			# ############################################################################
			# Window opening
			# ############################################################################

			self.winGrid = QtGui.QGridLayout()
			wrow = 0

			# enable window checkbox
			self.winCB = QtGui.QCheckBox(translate('wallFrame', 'Add window opening'), self)
			self.winCB.setCheckState(QtCore.Qt.Unchecked)
			self.winCB.stateChanged.connect(self.toggleWindow)
			self.winGrid.addWidget(self.winCB, wrow, 0, 1, 2)
			wrow += 1

			# window width
			self.wwL = QtGui.QLabel(translate('wallFrame', 'Window width (mm):'), self)
			self.wwE = QtGui.QLineEdit(self)
			self.wwE.setText(str(gDefaults["windowWidth"]))
			self.wwE.setFixedWidth(tfsize)
			self.wwE.setEnabled(False)
			self.winGrid.addWidget(self.wwL, wrow, 0)
			self.winGrid.addWidget(self.wwE, wrow, 1)
			wrow += 1

			# window height
			self.wwhL = QtGui.QLabel(translate('wallFrame', 'Window height (mm):'), self)
			self.wwhE = QtGui.QLineEdit(self)
			self.wwhE.setText(str(gDefaults["windowHeight"]))
			self.wwhE.setFixedWidth(tfsize)
			self.wwhE.setEnabled(False)
			self.winGrid.addWidget(self.wwhL, wrow, 0)
			self.winGrid.addWidget(self.wwhE, wrow, 1)
			wrow += 1

			# sill height
			self.wshL = QtGui.QLabel(translate('wallFrame', 'Sill height (mm):'), self)
			self.wshE = QtGui.QLineEdit(self)
			self.wshE.setText(str(gDefaults["windowSillHeight"]))
			self.wshE.setFixedWidth(tfsize)
			self.wshE.setEnabled(False)
			self.winGrid.addWidget(self.wshL, wrow, 0)
			self.winGrid.addWidget(self.wshE, wrow, 1)
			wrow += 1

			self.groupWin = QtGui.QGroupBox(translate('wallFrame', 'Window opening'), self)
			self.groupWin.setLayout(self.winGrid)

			# ############################################################################
			# Info label
			# ############################################################################

			self.infoLabel = QtGui.QLabel("", self)
			self.infoLabel.setWordWrap(True)

			# ############################################################################
			# Buttons
			# ############################################################################

			self.createBtn = QtGui.QPushButton(translate('wallFrame', 'Generate wall frame'), self)
			self.createBtn.clicked.connect(self.generateFrame)
			self.createBtn.setFixedHeight(40)

			self.closeBtn = QtGui.QPushButton(translate('wallFrame', 'Close'), self)
			self.closeBtn.clicked.connect(self.close)

			# ############################################################################
			# Layout
			# ############################################################################

			self.layout = QtGui.QVBoxLayout()
			self.layout.addWidget(self.groupWall)
			self.layout.addWidget(self.groupWin)
			self.layout.addWidget(self.infoLabel)
			self.layout.addStretch()
			self.layout.addWidget(self.createBtn)
			self.layout.addWidget(self.closeBtn)
			self.setLayout(self.layout)

			# show window
			self.show()

		# ############################################################################
		# actions
		# ############################################################################

		def toggleWindow(self, state):
			enabled = state == QtCore.Qt.Checked
			self.wwE.setEnabled(enabled)
			self.wwhE.setEnabled(enabled)
			self.wshE.setEnabled(enabled)

		def generateFrame(self):

			try:
				wallLength = float(self.wlE.text())
				wallHeight = float(self.whE.text())
				studSpacing = float(self.ssCombo.currentText())
				lumberName = self.lsCombo.currentText()
				timberClass = self.tcCombo.currentText()
				windowEnabled = self.winCB.isChecked()
				windowWidth = float(self.wwE.text())
				windowHeight = float(self.wwhE.text())
				windowSillHeight = float(self.wshE.text())
			except:
				self.infoLabel.setText(translate('wallFrame',
					'Error: please enter valid numeric values.'))
				return

			# validate
			if wallLength <= 0 or wallHeight <= 0:
				self.infoLabel.setText(translate('wallFrame',
					'Error: wall dimensions must be positive.'))
				return

			lumber = get_lumber(lumberName)
			if lumber is None:
				self.infoLabel.setText(translate('wallFrame',
					'Error: unknown lumber size.'))
				return

			# check document
			doc = FreeCAD.activeDocument()
			if doc is None:
				doc = FreeCAD.newDocument("TimberFrame")

			# find next group number
			groupName = "WallFrame_001"
			idx = 1
			while doc.getObject(groupName.replace("_", "").replace("0", "")) is not None:
				idx += 1
				groupName = "WallFrame_" + str(idx).zfill(3)

			# generate wall
			objects = generateWallFrame(
				doc,
				wallLength,
				wallHeight,
				studSpacing,
				lumberName,
				timberClass,
				windowEnabled,
				windowWidth,
				windowHeight,
				windowSillHeight,
			)

			if len(objects) == 0:
				self.infoLabel.setText(translate('wallFrame',
					'Error: no members generated.'))
				return

			# group objects
			group = doc.addObject("App::DocumentObjectGroup", "WallFrame")
			group.Label = groupName
			for obj in objects:
				group.addObject(obj)

			doc.recompute()
			FreeCADGui.activeDocument().activeView().viewIsometric()
			FreeCADGui.SendMsgToActiveView("ViewFit")

			# info
			memberTypes = {}
			for obj in objects:
				mt = obj.MemberType
				memberTypes[mt] = memberTypes.get(mt, 0) + 1

			info = translate('wallFrame', 'Created') + " " + groupName + ":\n"
			for mt, count in sorted(memberTypes.items()):
				info += "  " + str(count) + "x " + mt + "\n"
			info += translate('wallFrame', 'Lumber') + ": " + lumberName
			info += " (" + str(lumber["actual_width"]) + "x"
			info += str(lumber["actual_height"]) + " mm)"

			self.infoLabel.setText(info)
			FreeCAD.Console.PrintMessage(info + "\n")

	# ############################################################################
	# show
	# ############################################################################

	form = QtMainClass()


# ############################################################################
# entry point — called by FreeCAD command class in loadTools.py
# ############################################################################

showQtGUI()
