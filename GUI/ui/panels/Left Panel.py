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
    QCheckBox,
    QPushButton,
    QScrollArea,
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
        layout.addWidget(self._build_active_section())
        layout.addWidget(footer)

        self._workspace = None  # Will be set by connect_workspace()
        self._active_rows: dict = {}  # signal_name -> {row, checkbox}

        self._init_base_categories()
        self.populate_tree()

    def _count_signals(self, frames):
        return sum(len(frame.signals) for frame in frames)

    # ------------------------------------------------------------------
    # Active Signals Section
    # ------------------------------------------------------------------

    def _build_active_section(self) -> QFrame:
        """Builds the collapsible 'Active Signals' panel beneath the tree."""
        section = QFrame()
        section.setObjectName("panelFooter")
        outer = QVBoxLayout(section)
        outer.setContentsMargins(0, 6, 0, 0)
        outer.setSpacing(4)

        # Section header with toggle
        hdr = QHBoxLayout()
        hdr.setContentsMargins(4, 0, 4, 0)

        self._active_title = QLabel("▼ Active Signals")
        self._active_title.setObjectName("panelSubtitle")
        self._active_title.setStyleSheet(
            "font-size:8pt; font-weight:700; color:#76D435; "
            "background:transparent; letter-spacing:1px;"
        )

        self._active_count_lbl = QLabel("0 plotted")
        self._active_count_lbl.setObjectName("panelSubtitle")
        self._active_count_lbl.setStyleSheet(
            "font-size:8pt; color:#4E5D72; background:transparent;"
        )

        hdr.addWidget(self._active_title)
        hdr.addStretch(1)
        hdr.addWidget(self._active_count_lbl)
        outer.addLayout(hdr)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:#1E2A38;")
        outer.addWidget(sep)

        # Scrollable list of active signal rows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setFixedHeight(140)
        scroll.setStyleSheet("background:transparent;")

        self._active_content = QWidget()
        self._active_content.setStyleSheet("background:transparent;")
        self._active_layout = QVBoxLayout(self._active_content)
        self._active_layout.setContentsMargins(0, 0, 0, 0)
        self._active_layout.setSpacing(3)
        self._active_layout.addStretch()

        scroll.setWidget(self._active_content)
        outer.addWidget(scroll)

        self._active_scroll = scroll
        return section

    def connect_workspace(self, workspace_panel):
        """
        Wire this panel to a WorkspacePanel.
        Call this after both panels are constructed (from app.py).
        """
        self._workspace = workspace_panel
        workspace_panel.signal_plot_added.connect(self._add_active_row)
        workspace_panel.signal_plot_removed.connect(self._remove_active_row)

    def _add_active_row(self, signal_name: str, color: str):
        """Insert an active-signal row (called when workspace plots a signal)."""
        if signal_name in self._active_rows:
            return  # Already present

        row = QFrame()
        row.setStyleSheet(
            "QFrame { background:#0F1419; border:1px solid #1E2A38; border-radius:4px; }"
        )

        rl = QHBoxLayout(row)
        rl.setContentsMargins(6, 4, 4, 4)
        rl.setSpacing(4)

        # Color indicator
        dot = QLabel("●")
        dot.setFixedWidth(14)
        dot.setStyleSheet(
            f"color:{color}; font-size:10pt; background:transparent; border:none;"
        )

        # Visibility checkbox
        chk = QCheckBox(signal_name)
        chk.setChecked(True)
        chk.setStyleSheet(
            "QCheckBox { font-size:8pt; color:#C8D1DC; background:transparent; border:none; }"
            "QCheckBox::indicator { width:13px; height:13px; }"
        )
        chk.setToolTip(f"Show / Hide {signal_name}")
        chk.toggled.connect(
            lambda checked, n=signal_name: (
                self._workspace.set_signal_visible(n, checked)
                if self._workspace else None
            )
        )

        # Focus (auto-scale Y) button
        focus_btn = QPushButton("⊙")
        focus_btn.setFixedSize(20, 20)
        focus_btn.setToolTip(f"Auto-scale Y axis for {signal_name}")
        focus_btn.setStyleSheet(
            "QPushButton { background:#151C24; border:1px solid #2A3A4E; "
            "border-radius:3px; color:#76D435; font-size:9pt; padding:0; }"
            "QPushButton:hover { border-color:#76D435; background:#1A3020; }"
        )
        focus_btn.clicked.connect(
            lambda _, n=signal_name: (
                self._workspace.focus_signal(n) if self._workspace else None
            )
        )

        # Remove button
        rm_btn = QPushButton("✕")
        rm_btn.setFixedSize(20, 20)
        rm_btn.setToolTip(f"Remove {signal_name} from workspace")
        rm_btn.setStyleSheet(
            "QPushButton { background:#151C24; border:1px solid #2A3A4E; "
            "border-radius:3px; color:#FF4D6A; font-size:8pt; padding:0; }"
            "QPushButton:hover { border-color:#FF4D6A; background:#2A1020; }"
        )
        rm_btn.clicked.connect(
            lambda _, n=signal_name: (
                self._workspace.remove_signal(n) if self._workspace else None
            )
        )

        rl.addWidget(dot)
        rl.addWidget(chk, stretch=1)
        rl.addWidget(focus_btn)
        rl.addWidget(rm_btn)

        # Insert before the trailing stretch
        insert_idx = self._active_layout.count() - 1
        self._active_layout.insertWidget(insert_idx, row)

        self._active_rows[signal_name] = {"row": row, "checkbox": chk}
        self._update_active_count()

    def _remove_active_row(self, signal_name: str):
        """Remove an active-signal row (called when workspace removes a signal)."""
        entry = self._active_rows.pop(signal_name, None)
        if entry is None:
            return
        widget = entry["row"]
        self._active_layout.removeWidget(widget)
        widget.setParent(None)
        widget.deleteLater()
        self._update_active_count()

    def _update_active_count(self):
        count = len(self._active_rows)
        self._active_count_lbl.setText(f"{count} plotted")

    def _is_decoded(self, signal, frame=None):
        """
        Returns True if the signal exists
        in the decoded database.
        """

        if self.decoded_database is None:
            return False

        if frame is not None:
            frame_id = getattr(frame, 'can_id', getattr(frame, 'lin_id', None))
            if frame_id is not None and f"{frame_id}.{signal.signal_name}" in self.decoded_database.signal_series:
                return True

        return any(
            k.endswith(f".{signal.signal_name}")
            for k in self.decoded_database.signal_series.keys()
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
                decoded = self._is_decoded(signal, frame)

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
                decoded = self._is_decoded(signal, frame)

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
            f"color: {'#76D435' if has_can else '#4E5D72'}; font-size: 9pt; font-weight: 600;"
        )

        self.lin_status.setProperty("status", "normal" if has_lin else "inactive")
        self.lin_status.setStyleSheet(
            f"color: {'#76D435' if has_lin else '#4E5D72'}; font-size: 9pt; font-weight: 600;"
        )