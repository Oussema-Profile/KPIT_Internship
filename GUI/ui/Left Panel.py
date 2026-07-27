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
    QComboBox,
)


class LeftPanel(QWidget):
    signal_selected = pyqtSignal(object, object, str)

    def __init__(self, can_frames=None, lin_frames=None):
        super().__init__()
        self.setObjectName("panel")
        self.can_frames = can_frames if can_frames else []
        self.lin_frames = lin_frames if lin_frames else []
        self.decoded_database = None

        # Header
        title = QLabel("📡 Signal Explorer")
        title.setObjectName("panelTitle")

        total_sig = self._count_signals(self.can_frames) + self._count_signals(self.lin_frames)
        self.subtitle = QLabel(
            f"{len(self.can_frames)} CAN / "
            f"{len(self.lin_frames)} LIN frames | "
            f"{total_sig} signals"
        )
        self.subtitle.setObjectName("panelSubtitle")

        header = QVBoxLayout()
        header.setSpacing(4)
        header.addWidget(title)
        header.addWidget(self.subtitle)

        # Filter bar with protocol selector
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(8)

        self.protocol_filter = QComboBox()
        self.protocol_filter.addItems(["All", "CAN Only", "LIN Only"])
        self.protocol_filter.setMinimumWidth(100)
        self.protocol_filter.currentTextChanged.connect(self._on_protocol_filter)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Filter by signal, frame, ID, ECU, or channel...")
        self.search.textChanged.connect(self.apply_filter)

        filter_bar.addWidget(self.protocol_filter)
        filter_bar.addWidget(self.search, 1)

        # Tree
        self.tree = QTreeWidget()
        self.tree.setObjectName("signalTree")
        self.tree.setHeaderLabels(["Network / Signal", "Details"])
        self.tree.setAlternatingRowColors(True)
        self.tree.itemSelectionChanged.connect(self.emit_selected_signal)

        # Footer with quick stats
        footer = self._build_footer()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(header)
        layout.addLayout(filter_bar)
        layout.addWidget(self.tree, 1)
        layout.addWidget(footer)

        self._init_base_categories()
        self.populate_tree()

    def _count_signals(self, frames):
        return sum(len(frame.signals) for frame in frames)

    def _is_decoded(self, signal):
        """
        Returns True if the signal exists
        in the decoded database.
        """

        if self.decoded_database is None:
            return False

        return (
                signal.signal_name
                in self.decoded_database.signal_series
        )

    def _build_footer(self):
        footer = QFrame()
        footer.setObjectName("panelFooter")
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(16)

        self.can_status = QLabel("● CAN CH1")
        self.can_status.setObjectName("statusIndicator")
        self.can_status.setProperty("status", "inactive")

        self.lin_status = QLabel("● LIN CH3")
        self.lin_status.setObjectName("statusIndicator")
        self.lin_status.setProperty("status", "inactive")

        self.footer_count = QLabel("0 items")
        self.footer_count.setObjectName("panelSubtitle")

        layout.addWidget(self.can_status)
        layout.addWidget(self.lin_status)
        layout.addStretch(1)
        layout.addWidget(self.footer_count)

        return footer

    def _init_base_categories(self):
        """Initializes pure hardware network structures exclusively."""
        self.can_root = QTreeWidgetItem(self.tree, ["🟦 CAN Bus", "Channel 1 / 2"])
        self.lin_root = QTreeWidgetItem(self.tree, ["🟩 LIN Bus", "Channel 3 / 4"])

        self.can_root.setExpanded(True)
        self.lin_root.setExpanded(True)

    def populate_tree(self):
        for frame in self.can_frames:
            frame_item = QTreeWidgetItem(
                self.can_root,
                [f"📦 {frame.frame_name}", f"ID 0x{frame.can_id:X}"]
            )
            frame_item.setToolTip(0, f"ECU: {getattr(frame, 'ecu', 'Unknown')}\nChannel: CAN_CH1")
            frame_item.setData(0, Qt.ItemDataRole.UserRole, ("frame", frame, "CAN"))

            for signal in frame.signals:
                decoded = self._is_decoded(signal)

                icon = "🟢" if decoded else "⚪"

                detail = (
                    f"{signal.unit or '-'} | "
                    f"bit {signal.start_bit}:{signal.signal_length}"
                )

                signal_item = QTreeWidgetItem(
                    frame_item,
                    [
                        f"  └─ {icon} {signal.signal_name}",
                        detail
                    ]
                )
                signal_item.setData(0, Qt.ItemDataRole.UserRole, ("signal", frame, signal))

        for frame in self.lin_frames:
            frame_item = QTreeWidgetItem(
                self.lin_root,
                [f"📦 {frame.frame_name}", f"PID 0x{frame.lin_id:X}"]
            )
            frame_item.setToolTip(0, f"ECU: {getattr(frame, 'ecu', 'Unknown')}\nChannel: LIN_CH3")
            frame_item.setData(0, Qt.ItemDataRole.UserRole, ("frame", frame, "LIN"))

            for signal in frame.signals:
                decoded = self._is_decoded(signal)

                icon = "🟢" if decoded else "⚪"

                detail = (
                    f"{getattr(signal, 'unit', '-')} | "
                    f"bit {getattr(signal, 'start_bit', 0)}:"
                    f"{getattr(signal, 'signal_length', 0)}"
                )

                signal_item = QTreeWidgetItem(
                    frame_item,
                    [
                        f"  └─ {icon} {signal.signal_name}",
                        detail
                    ]
                )
                signal_item.setData(0, Qt.ItemDataRole.UserRole, ("signal", frame, signal))

        self.tree.expandToDepth(1)
        self.tree.resizeColumnToContents(0)
        self._update_footer_count()

    def _update_footer_count(self):
        """Updates the footer item count."""
        total = sum(1 for _ in self._all_tree_items())
        self.footer_count.setText(f"{total} items")

    def _all_tree_items(self):
        """Generator to iterate all tree items."""
        for i in range(self.tree.topLevelItemCount()):
            root = self.tree.topLevelItem(i)
            yield root
            for j in range(root.childCount()):
                yield root.child(j)
                for k in range(root.child(j).childCount()):
                    yield root.child(j).child(k)

    def _on_protocol_filter(self, text):
        """Handles protocol filter combo changes."""
        if text == "CAN Only":
            self.can_root.setHidden(False)
            self.lin_root.setHidden(True)
        elif text == "LIN Only":
            self.can_root.setHidden(True)
            self.lin_root.setHidden(False)
        else:
            self.can_root.setHidden(False)
            self.lin_root.setHidden(False)
        self._update_footer_count()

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

    def load_database(
            self,
            database,
            decoded_database=None
    ):
        """
        Reload the explorer with the latest
        communication database and decoded data.
        """

        self.can_frames = list(database.can_frames.values())
        self.lin_frames = list(database.lin_frames.values())

        self.decoded_database = decoded_database

        self.refresh_tree()
    def refresh_tree(self):
        """Clear and rebuild the entire tree."""
        self.tree.clear()
        self._init_base_categories()
        self.populate_tree()

        total_signals = (
            self._count_signals(self.can_frames) +
            self._count_signals(self.lin_frames)
        )

        self.subtitle.setText(
            f"{len(self.can_frames)} CAN / "
            f"{len(self.lin_frames)} LIN frames | "
            f"{total_signals} signals"
        )

        # Update status indicators
        has_can = len(self.can_frames) > 0
        has_lin = len(self.lin_frames) > 0

        self.can_status.setProperty("status", "normal" if has_can else "inactive")
        self.can_status.setStyleSheet(
            f"color: {'#8bd450' if has_can else '#8e9bad'}; font-size: 9pt; font-weight: 600;"
        )

        self.lin_status.setProperty("status", "normal" if has_lin else "inactive")
        self.lin_status.setStyleSheet(
            f"color: {'#8bd450' if has_lin else '#8e9bad'}; font-size: 9pt; font-weight: 600;"
        )