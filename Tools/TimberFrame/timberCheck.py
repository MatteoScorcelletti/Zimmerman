"""
Timber Check — FreeCAD GUI tool for Eurocode 5 beam structural verification.

Wraps timberStatics.py in a PySide Qt dialog. Allows checking beams,
suggesting sizes, and finding max spans.
"""

import FreeCAD, FreeCADGui
from PySide import QtGui, QtCore
import os, sys

sys.path.insert(0, os.path.dirname(__file__))

from lumberLibrary import LUMBER_SIZES, TIMBER_CLASSES
from timberStatics import check_beam, suggest_beam_size, max_span_for_beam, DISCLAIMER

translate = FreeCAD.Qt.translate

# ############################################################################
# Lumber options for combo
# ############################################################################

gLumberOptions = [
	"45x90", "45x120", "45x145", "45x170", "45x195", "45x220",
	"60x120", "60x160", "80x160", "80x200",
	"100x100", "120x120", "140x140", "160x160",
	"2x4", "2x6", "2x8", "2x10", "2x12", "4x4", "4x6", "6x6",
]

gTimberClasses = [
	"C14", "C16", "C18", "C20", "C22", "C24", "C27", "C30", "C35", "C40",
	"GL24h", "GL28h", "GL32h",
]

gLoadDurations = [
	"permanent", "long_term", "medium_term", "short_term", "instantaneous",
]

# ############################################################################
# Qt Main
# ############################################################################

userCancelled = "Cancelled"
userOK = "OK"


def showQtGUI():

	class QtMainClass(QtGui.QDialog):

		toolSW = 420
		toolSH = 580

		def __init__(self):
			super(QtMainClass, self).__init__()
			self.initUI()

		def initUI(self):

			self.result = userCancelled
			self.setWindowTitle(translate('timberCheck', 'Timber Structure Check (Eurocode 5)'))
			self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
			self.setMinimumSize(self.toolSW, self.toolSH)

			tfsize = 120
			row = 0

			# ############################################################
			# Beam parameters
			# ############################################################

			self.beamGrid = QtGui.QGridLayout()

			# span
			self.spanL = QtGui.QLabel(translate('timberCheck', 'Span (mm):'), self)
			self.spanE = QtGui.QLineEdit(self)
			self.spanE.setText("4000")
			self.spanE.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.spanL, row, 0)
			self.beamGrid.addWidget(self.spanE, row, 1)
			row += 1

			# load
			self.loadL = QtGui.QLabel(translate('timberCheck', 'Load (kN/m):'), self)
			self.loadE = QtGui.QLineEdit(self)
			self.loadE.setText("3.0")
			self.loadE.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.loadL, row, 0)
			self.beamGrid.addWidget(self.loadE, row, 1)
			row += 1

			# lumber size
			self.lsL = QtGui.QLabel(translate('timberCheck', 'Lumber size:'), self)
			self.lsCombo = QtGui.QComboBox(self)
			self.lsCombo.addItems(gLumberOptions)
			self.lsCombo.setCurrentIndex(4)  # 45x195
			self.lsCombo.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.lsL, row, 0)
			self.beamGrid.addWidget(self.lsCombo, row, 1)
			row += 1

			# timber class
			self.tcL = QtGui.QLabel(translate('timberCheck', 'Timber class:'), self)
			self.tcCombo = QtGui.QComboBox(self)
			self.tcCombo.addItems(gTimberClasses)
			self.tcCombo.setCurrentIndex(5)  # C24
			self.tcCombo.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.tcL, row, 0)
			self.beamGrid.addWidget(self.tcCombo, row, 1)
			row += 1

			# service class
			self.scL = QtGui.QLabel(translate('timberCheck', 'Service class:'), self)
			self.scCombo = QtGui.QComboBox(self)
			self.scCombo.addItems(["1", "2", "3"])
			self.scCombo.setCurrentIndex(0)
			self.scCombo.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.scL, row, 0)
			self.beamGrid.addWidget(self.scCombo, row, 1)
			row += 1

			# load duration
			self.ldL = QtGui.QLabel(translate('timberCheck', 'Load duration:'), self)
			self.ldCombo = QtGui.QComboBox(self)
			self.ldCombo.addItems(gLoadDurations)
			self.ldCombo.setCurrentIndex(2)  # medium_term
			self.ldCombo.setFixedWidth(tfsize)
			self.beamGrid.addWidget(self.ldL, row, 0)
			self.beamGrid.addWidget(self.ldCombo, row, 1)
			row += 1

			self.groupBeam = QtGui.QGroupBox(translate('timberCheck', 'Beam parameters'), self)
			self.groupBeam.setLayout(self.beamGrid)

			# ############################################################
			# Buttons
			# ############################################################

			self.checkBtn = QtGui.QPushButton(translate('timberCheck', 'Check beam'), self)
			self.checkBtn.clicked.connect(self.runCheck)
			self.checkBtn.setFixedHeight(40)

			self.suggestBtn = QtGui.QPushButton(translate('timberCheck', 'Suggest smallest beam'), self)
			self.suggestBtn.clicked.connect(self.runSuggest)

			self.maxSpanBtn = QtGui.QPushButton(translate('timberCheck', 'Find max span'), self)
			self.maxSpanBtn.clicked.connect(self.runMaxSpan)

			self.closeBtn = QtGui.QPushButton(translate('timberCheck', 'Close'), self)
			self.closeBtn.clicked.connect(self.close)

			# ############################################################
			# Results
			# ############################################################

			self.resultText = QtGui.QTextEdit(self)
			self.resultText.setReadOnly(True)
			self.resultText.setMinimumHeight(180)

			# ############################################################
			# Layout
			# ############################################################

			self.layout = QtGui.QVBoxLayout()
			self.layout.addWidget(self.groupBeam)
			self.layout.addWidget(self.checkBtn)
			self.layout.addWidget(self.suggestBtn)
			self.layout.addWidget(self.maxSpanBtn)
			self.layout.addWidget(self.resultText)
			self.layout.addWidget(self.closeBtn)
			self.setLayout(self.layout)

			self.show()

		# ############################################################
		# helpers
		# ############################################################

		def getParams(self):
			"""Read common parameters from GUI fields."""
			span = float(self.spanE.text())
			load = float(self.loadE.text())
			lumberName = self.lsCombo.currentText()
			timberClass = self.tcCombo.currentText()
			serviceClass = int(self.scCombo.currentText())
			loadDuration = self.ldCombo.currentText()

			lumber = LUMBER_SIZES.get(lumberName)
			if lumber is None:
				raise ValueError("Unknown lumber: " + lumberName)

			return {
				"span": span,
				"load": load,
				"lumber": lumber,
				"lumberName": lumberName,
				"timberClass": timberClass,
				"serviceClass": serviceClass,
				"loadDuration": loadDuration,
			}

		# ############################################################
		# actions
		# ############################################################

		def runCheck(self):
			try:
				p = self.getParams()
			except Exception as e:
				self.resultText.setText(str(e))
				return

			w = p["lumber"]["actual_width"]
			h = p["lumber"]["actual_height"]

			try:
				r = check_beam(
					span_mm=p["span"],
					width_mm=w,
					height_mm=h,
					load_kN_per_m=p["load"],
					timber_class=p["timberClass"],
					service_class=p["serviceClass"],
					load_duration=p["loadDuration"],
				)
			except Exception as e:
				self.resultText.setText("Error: " + str(e))
				return

			status = "PASS" if r["pass_fail"] else "FAIL"
			txt = "<b>Beam check: " + status + "</b><br><br>"
			txt += "<b>" + p["lumberName"] + "</b>"
			txt += " (" + str(w) + "x" + str(h) + " mm)"
			txt += ", " + p["timberClass"]
			txt += ", span " + str(int(p["span"])) + " mm"
			txt += ", load " + str(p["load"]) + " kN/m<br><br>"

			txt += "<table>"
			txt += "<tr><td>Bending:</td><td>" + str(r["sigma_md"]) + " / "
			txt += str(r["f_md"]) + " MPa</td><td>ratio "
			txt += str(r["bending_ratio"]) + "</td></tr>"

			txt += "<tr><td>Shear:</td><td>" + str(r["tau_vd"]) + " / "
			txt += str(r["f_vd"]) + " MPa</td><td>ratio "
			txt += str(r["shear_ratio"]) + "</td></tr>"

			txt += "<tr><td>Deflection:</td><td>" + str(r["delta_mm"]) + " / "
			txt += str(r["delta_limit_mm"]) + " mm</td><td>ratio "
			txt += str(r["deflection_ratio"]) + "</td></tr>"
			txt += "</table><br>"

			if r["suggestions"]:
				txt += "<b>Suggestions:</b><ul>"
				for s in r["suggestions"]:
					txt += "<li>" + s + "</li>"
				txt += "</ul>"

			txt += "<br><i>" + DISCLAIMER[:120] + "...</i>"

			self.resultText.setHtml(txt)

		def runSuggest(self):
			try:
				p = self.getParams()
			except Exception as e:
				self.resultText.setText(str(e))
				return

			system = p["lumber"]["system"]

			try:
				s = suggest_beam_size(
					span_mm=p["span"],
					load_kN_per_m=p["load"],
					timber_class=p["timberClass"],
					service_class=p["serviceClass"],
					load_duration=p["loadDuration"],
					system=system,
				)
			except Exception as e:
				self.resultText.setText("Error: " + str(e))
				return

			if s is None:
				txt = "No standard " + system + " size is adequate.<br>"
				txt += "Consider glulam, reduced span, or reduced load."
				self.resultText.setHtml(txt)
				return

			r = s["check_result"]
			txt = "<b>Suggested: " + s["nominal"] + "</b>"
			txt += " (" + str(s["width"]) + "x" + str(s["height"]) + " mm)<br><br>"
			txt += "Bending ratio: " + str(r["bending_ratio"]) + "<br>"
			txt += "Shear ratio: " + str(r["shear_ratio"]) + "<br>"
			txt += "Deflection ratio: " + str(r["deflection_ratio"]) + "<br>"
			self.resultText.setHtml(txt)

		def runMaxSpan(self):
			try:
				p = self.getParams()
			except Exception as e:
				self.resultText.setText(str(e))
				return

			w = p["lumber"]["actual_width"]
			h = p["lumber"]["actual_height"]

			try:
				m = max_span_for_beam(
					width_mm=w,
					height_mm=h,
					load_kN_per_m=p["load"],
					timber_class=p["timberClass"],
					service_class=p["serviceClass"],
					load_duration=p["loadDuration"],
				)
			except Exception as e:
				self.resultText.setText("Error: " + str(e))
				return

			txt = "<b>Max span: " + str(m["max_span_mm"]) + " mm</b><br><br>"
			txt += "For " + p["lumberName"]
			txt += " (" + str(w) + "x" + str(h) + " mm)"
			txt += ", " + p["timberClass"]
			txt += ", load " + str(p["load"]) + " kN/m<br><br>"

			if m["check_result"]:
				r = m["check_result"]
				txt += "At max span:<br>"
				txt += "Bending ratio: " + str(r["bending_ratio"]) + "<br>"
				txt += "Shear ratio: " + str(r["shear_ratio"]) + "<br>"
				txt += "Deflection ratio: " + str(r["deflection_ratio"]) + "<br>"

			self.resultText.setHtml(txt)

	form = QtMainClass()


showQtGUI()
