from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class LeftPanel(QWidget):
    signal_selected = pyqtSignal(object, object, str)

    def __init__(self, can_frames=None, lin_frames=None):
        super().__init__()
        self.setObjectName("panel")
        self.can_frames = can_frames if can_frames else []
        self.lin_frames = lin_frames if lin_frames else []

        title = QLabel("Signal Explorer")
        title.setObjectName("panelTitle")

        # Dynamic metric tracking strings
        total_sig = self._count_signals(self.can_frames) + self._count_signals(self.lin_frames)
        subtitle = QLabel(f"{len(self.can_frames)} CAN / {len(self.lin_frames)} LIN frames | {total_sig} signals")
        subtitle.setObjectName("panelSubtitle")

        header = QVBoxLayout()
        header.setSpacing(2)
        header.addWidget(title)
        header.addWidget(subtitle)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by signal, frame, ID, ECU, or channel")
        self.search.textChanged.connect(self.apply_filter)

        self.tree = QTreeWidget()
        self.tree.setObjectName("signalTree")
        self.tree.setHeaderLabels(["Network / Signal", "Details"])
        self.tree.setAlternatingRowColors(True)
        self.tree.itemSelectionChanged.connect(self.emit_selected_signal)

        footer = self._build_footer()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addLayout(header)
        layout.addWidget(self.search)
        layout.addWidget(self.tree, 1)
        layout.addWidget(footer)

        self._init_base_categories()
        self.populate_tree()

    def _count_signals(self, frames):
        return sum(len(frame.signals) for frame in frames)

    def _build_footer(self):
        footer = QFrame()
        footer.setObjectName("panelFooter")
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(10)
        layout.addWidget(QLabel("CAN CH1"))
        layout.addWidget(QLabel("LIN CH3"))
        layout.addStretch(1)
        return footer

    def _init_base_categories(self):
        """Initializes pure hardware network structures exclusively."""
        self.can_root = QTreeWidgetItem(self.tree, ["CAN Bus", "Channel 1 / 2"])
        self.lin_root = QTreeWidgetItem(self.tree, ["LIN Bus", "Channel 3 / 4"])

        self.can_root.setExpanded(True)
        self.lin_root.setExpanded(True)

    def populate_tree(self):
        for frame in self.can_frames:
            frame_item = QTreeWidgetItem(self.can_root, [frame.frame_name, f"ID {frame.can_id}"])
            frame_item.setToolTip(0, f"ECU: {getattr(frame, 'ecu', 'Unknown')}\nChannel: CAN_CH1")
            frame_item.setData(0, Qt.ItemDataRole.UserRole, ("frame", frame, "CAN"))

            for signal in frame.signals:
                detail = f"{signal.unit or '-'} | bit {signal.start_bit}:{signal.signal_length}"
                signal_item = QTreeWidgetItem(frame_item, [signal.signal_name, detail])
                signal_item.setData(0, Qt.ItemDataRole.UserRole, ("signal", frame, signal))

        for frame in self.lin_frames:
            frame_item = QTreeWidgetItem(
                self.lin_root,
                [frame.frame_name, f"NAD/ID {getattr(frame, 'lin_id', 'N/A')}"],
            )
            frame_item.setToolTip(0, f"ECU: {getattr(frame, 'ecu', 'Unknown')}\nChannel: LIN_CH3")
            frame_item.setData(0, Qt.ItemDataRole.UserRole, ("frame", frame, "LIN"))

            for signal in frame.signals:
                signal_item = QTreeWidgetItem(frame_item, [signal.signal_name, getattr(signal, "unit", "-")])
                signal_item.setData(0, Qt.ItemDataRole.UserRole, ("signal", frame, signal))

        self.tree.expandToDepth(1)
        self.tree.resizeColumnToContents(0)

    def apply_filter(self, text):
        query = text.strip().lower()
        for root_idx in range(self.tree.topLevelItemCount()):
            root = self.tree.topLevelItem(root_idx)
            self._filter_node_recursive(root, query)

    def _filter_node_recursive(self, item, query):
        tooltip_text = (item.toolTip(0) or "").lower()
        item_match = query in item.text(0).lower() or query in item.text(1).lower() or query in tooltip_text
        child_match = False

        for idx in range(item.childCount()):
            child = item.child(idx)
            if child.childCount() > 0:
                self._filter_node_recursive(child, query)
                child_match = child_match or not child.isHidden()
            else:
                visible = item_match or query in child.text(0).lower() or query in child.text(1).lower()
                child.setHidden(bool(query) and not visible)
                child_match = child_match or visible

        is_root = item in [self.can_root, self.lin_root]
        item.setHidden(bool(query) and not (item_match or child_match) and not is_root)
        if query and child_match:
            item.setExpanded(True)

    def emit_selected_signal(self):
        selected = self.tree.selectedItems()
        if not selected:
            return

        meta = selected[0].data(0, Qt.ItemDataRole.UserRole)
        if meta and meta[0] == "signal":
            parent_meta = selected[0].parent().data(0, Qt.ItemDataRole.UserRole)
            bus_type = parent_meta[2] if parent_meta else "Unknown"
            self.signal_selected.emit(meta[1], meta[2], bus_type)