"""Let users pick a valid combination without capturing individual keystrokes."""

from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from clipnest.global_shortcut import DEFAULT_SHORTCUT, KEYS, MODIFIERS, OFF, GlobalShortcut


class ShortcutDialog(QDialog):
    def __init__(self, shortcut: GlobalShortcut, parent):
        super().__init__(parent)
        self.shortcut = shortcut
        self.setWindowTitle("Quick panel shortcut")
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(14)
        title = QLabel("Quick panel shortcut")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        self.enabled = QCheckBox("Enable a global shortcut")
        layout.addWidget(self.enabled)
        row = QHBoxLayout()
        self.modifiers = QComboBox()
        self.modifiers.setAccessibleName("Modifier keys")
        self.modifiers.addItems(list(MODIFIERS))
        self.key = QComboBox()
        self.key.setAccessibleName("Letter or digit")
        self.key.addItems(list(KEYS))
        for box in (self.modifiers, self.key):
            self.enabled.toggled.connect(box.setEnabled)
        row.addWidget(self.modifiers, 2)
        row.addWidget(QLabel("+"))
        row.addWidget(self.key, 1)
        layout.addLayout(row)
        self.message = QLabel(shortcut.error or "Choose a combination you don't use in other apps.")
        self.message.setObjectName("shortcutMessage")
        self.message.setWordWrap(True)
        layout.addWidget(self.message)
        actions = QHBoxLayout()
        reset = QPushButton("Use default")
        reset.clicked.connect(lambda: self._select(DEFAULT_SHORTCUT))
        actions.addWidget(reset)
        actions.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)
        self.save_button = QPushButton("Save")
        self.save_button.setDefault(True)
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self._save)
        actions.addWidget(self.save_button)
        layout.addLayout(actions)
        self._select(shortcut.preferred)

    def _select(self, shortcut):
        self.enabled.setChecked(shortcut != OFF)
        if shortcut == OFF:
            self.modifiers.setEnabled(False)
            self.key.setEnabled(False)
            shortcut = DEFAULT_SHORTCUT
        modifiers, _, key = shortcut.rpartition("+")
        self.modifiers.setCurrentText(modifiers)
        self.key.setCurrentText(key)

    def _save(self):
        shortcut = OFF
        if self.enabled.isChecked():
            shortcut = f"{self.modifiers.currentText()}+{self.key.currentText()}"
        error = self.shortcut.change(shortcut)
        if error:
            self.message.setText(error)
        else:
            self.accept()
