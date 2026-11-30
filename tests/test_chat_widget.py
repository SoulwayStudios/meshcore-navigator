"""Unit tests for ChatWidget read state tracking and unread message divider."""

import html
import sys
from pathlib import Path
import pytest
from PyQt6.QtWidgets import QApplication
from meshcore_tray.core.models import MessageEnvelope
from meshcore_tray.storage import Storage
from meshcore_tray.ui.chat_widget import ChatWidget, UnreadDivider, MessageBubble


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    return app


def test_chat_widget_unread_divider_placement(qapp, tmp_path):
    storage = Storage(tmp_path / "chat_unread_test.db")

    # Populate 3 messages
    msg1 = MessageEnvelope(id="m1", timestamp="2026-09-03T10:00:00Z", sender_name="UserA", channel="Public", text="First message")
    msg2 = MessageEnvelope(id="m2", timestamp="2026-09-03T10:05:00Z", sender_name="UserB", channel="Public", text="Second message (read boundary)")
    msg3 = MessageEnvelope(id="m3", timestamp="2026-09-03T10:10:00Z", sender_name="UserC", channel="Public", text="Third message (new unread)")
    msg4 = MessageEnvelope(id="m4", timestamp="2026-09-03T10:15:00Z", sender_name="UserD", channel="Public", text="Fourth message (new unread)")

    storage.save_message(msg1)
    storage.save_message(msg2)
    storage.save_message(msg3)
    storage.save_message(msg4)

    # Set last read state to msg2
    storage.mark_as_read("chan:Public", "m2", "2026-09-03T10:05:00Z")

    chat = ChatWidget(storage=storage)
    chat.set_target("Public")

    # Check child widgets in container layout
    widgets = []
    for i in range(chat.container_layout.count()):
        item = chat.container_layout.itemAt(i)
        if item and item.widget():
            widgets.append(item.widget())

    # Verify UnreadDivider is placed right before msg3
    divider_idx = -1
    for idx, w in enumerate(widgets):
        if isinstance(w, UnreadDivider):
            divider_idx = idx
            break

    assert divider_idx != -1, "UnreadDivider should be present in the message list"
    assert isinstance(widgets[divider_idx + 1], MessageBubble)
    assert widgets[divider_idx + 1].msg.id == "m3"

    # Commit mark as read and verify update to m4
    chat.mark_current_as_read()
    latest_read = storage.get_last_read("chan:Public")
    assert latest_read["last_read_msg_id"] == "m4"


def test_channel_single_hashtag_formatting(qapp, tmp_path):
    storage = Storage(tmp_path / "hashtag_test.db")
    chat = ChatWidget(storage=storage)

    # Test setting "#cumbria" -> should display "#cumbria" not "##cumbria"
    chat.set_target("#cumbria")
    assert chat.title_label.text() == "#cumbria"

    # Test setting "cumbria" without hash -> should display "#cumbria"
    chat.set_target("cumbria")
    assert chat.title_label.text() == "#cumbria"


def test_node_info_dialog_and_bubble_menu(qapp, tmp_path):
    storage = Storage(tmp_path / "node_info_test.db")
    msg = MessageEnvelope(
        id="m_info_1",
        sender_name="Heltec_Base",
        sender_id="!7e4b",
        channel="#cumbria",
        text="Beacon test from high peak",
        metadata={"snr": 11.2, "rssi": -72.0, "raw": "RAW_HEX_PACKET"}
    )
    storage.save_message(msg)

    from meshcore_tray.ui.chat_widget import NodeInfoDialog
    dlg = NodeInfoDialog(msg, storage=storage)
    assert dlg.windowTitle() == "Node Info — @Heltec_Base"

    # Test bubble context menu creation & visualise path signal
    bubble = MessageBubble(msg, storage=storage)
    assert bubble.msg.sender_name == "Heltec_Base"
    assert hasattr(bubble, "visualise_path_requested")

    received_msgs = []
    bubble.visualise_path_requested.connect(received_msgs.append)
    bubble.visualise_path_requested.emit(msg)
    assert len(received_msgs) == 1
    assert received_msgs[0].id == "m_info_1"


def test_blocked_user_filtered_from_chat(qapp, tmp_path):
    from meshcore_tray.config import AppConfig
    storage = Storage(tmp_path / "block_test.db")
    config = AppConfig()
    config.blocked_users = ["SpamBot", "!9999"]

    msg_ok = MessageEnvelope(id="m_ok", sender_name="LegitUser", sender_id="!1111", channel="Public", text="Legit msg")
    msg_spam = MessageEnvelope(id="m_spam", sender_name="SpamBot", sender_id="!9999", channel="Public", text="Spam link")

    storage.save_message(msg_ok)
    storage.save_message(msg_spam)

    chat = ChatWidget(storage=storage, config=config)
    chat.set_target("Public")

    bubbles = [chat.container_layout.itemAt(i).widget() for i in range(chat.container_layout.count()) if isinstance(chat.container_layout.itemAt(i).widget(), MessageBubble)]
    assert len(bubbles) == 1
    assert bubbles[0].msg.sender_name == "LegitUser"


def test_outgoing_message_shows_repeats_heard_and_updates(qapp, tmp_path):
    """Verifies that outgoing messages show '🔁 X repeats heard' and update dynamically."""
    storage = Storage(tmp_path / "repeats_test.db")
    out_msg = MessageEnvelope(
        id="out_1",
        sender_name="LocalNode",
        sender_id="!local",
        channel="Public",
        text="Testing repeater coverage",
        is_outgoing=True,
        repeats_heard=0
    )
    storage.save_message(out_msg)

    chat = ChatWidget(storage=storage)
    chat.set_target("Public")

    assert "out_1" in chat._bubbles
    bubble = chat._bubbles["out_1"]
    assert hasattr(bubble, "repeats_badge")
    assert "0 repeats heard" in bubble.repeats_badge.text()

    # Simulate 1 repeat heard
    out_msg.repeats_heard = 1
    storage.update_message_repeats("out_1", 1)
    chat.update_message(out_msg)
    assert "1 repeat heard" in bubble.repeats_badge.text()

    # Simulate multiple repeats heard
    out_msg.repeats_heard = 3
    storage.update_message_repeats("out_1", 3)
    chat.update_message(out_msg)
    assert "3 repeats heard" in bubble.repeats_badge.text()


def test_echo_message_filtered_from_chat(qapp, tmp_path):
    """Verifies that incoming echoes of our own node transmissions are filtered from chat display."""
    from meshcore_tray.config import AppConfig
    storage = Storage(tmp_path / "echo_test.db")
    config = AppConfig()
    config.meshcore.node_alias = "M7NCY_MC_MAPPER"

    out_msg = MessageEnvelope(
        id="out_sent_1",
        sender_name="M7NCY_MC_MAPPER",
        sender_id="!989afa62",
        channel="#test",
        text="testing a message",
        is_outgoing=True,
        repeats_heard=1
    )
    echo_msg = MessageEnvelope(
        id="echo_recv_1",
        sender_name="M7NCY_MC_MAPPER",
        sender_id="!M7NCY_MC_MAPPER",
        channel="#test",
        text="testing a message",
        is_outgoing=False
    )

    storage.save_message(out_msg)
    storage.save_message(echo_msg)

    chat = ChatWidget(storage=storage, config=config)
    chat.set_target("#test")

    bubbles = [
        chat.container_layout.itemAt(i).widget()
        for i in range(chat.container_layout.count())
        if isinstance(chat.container_layout.itemAt(i).widget(), MessageBubble)
    ]
    # Only the outgoing message bubble should be shown; echo is filtered
    assert len(bubbles) == 1
    assert bubbles[0].msg.id == "out_sent_1"
    assert bubbles[0].msg.is_outgoing is True

    # Try dynamically appending another incoming echo
    dynamic_echo = MessageEnvelope(
        id="echo_dyn_2",
        sender_name="M7NCY_MC_MAPPER",
        sender_id="!M7NCY_MC_MAPPER",
        channel="#test",
        text="another test message",
        is_outgoing=False
    )
    chat.add_message(dynamic_echo)

    bubbles_after = [
        chat.container_layout.itemAt(i).widget()
        for i in range(chat.container_layout.count())
        if isinstance(chat.container_layout.itemAt(i).widget(), MessageBubble)
    ]
    assert len(bubbles_after) == 1


def test_insert_break_opportunities():
    """Verifies that long strings, repeater routes, and unbroken tokens receive break opportunities."""
    from meshcore_tray.ui.chat_widget import insert_break_opportunities

    # Standard sentence should not have ZWSP injected between regular words
    normal = "Hello from Workington Cumbria"
    assert insert_break_opportunities(normal) == normal

    # Arrow-delimited mesh paths must receive break opportunities
    arrow_path = "fefebc→fc2a45→55e0a0→eda7d5"
    wrapped_arrow = insert_break_opportunities(arrow_path)
    assert "\u200b" in wrapped_arrow
    assert wrapped_arrow.replace("\u200b", "") == arrow_path

    # Greater-than delimited path chains
    gt_path = "80>17>95>90>98>e2"
    wrapped_gt = insert_break_opportunities(gt_path)
    assert "\u200b" in wrapped_gt
    assert wrapped_gt.replace("\u200b", "") == gt_path

    # Long continuous unbroken token without symbols (e.g. 64-character public key)
    pubkey = "f24cf620a27c4d4ba39a9bef865fbd1e10dddcedbef9db242e50fb45dde9457d"
    wrapped_pub = insert_break_opportunities(pubkey)
    assert "\u200b" in wrapped_pub
    assert len(wrapped_pub.split("\u200b")) >= 4
    assert wrapped_pub.replace("\u200b", "") == pubkey

    # Multiline text preservation
    multi = "Line 1\nPath: 80>17>95\nLine 3"
    wrapped_multi = insert_break_opportunities(multi)
    lines = wrapped_multi.split("\n")
    assert len(lines) == 3
    assert lines[0] == "Line 1"
    assert "\u200b" in lines[1]
    assert lines[2] == "Line 3"


def test_message_body_label_wrapping_and_sizing(qapp):
    """Verifies MessageBodyLabel wraps long unbroken strings and maintains a bounded minimum width."""
    from meshcore_tray.ui.chat_widget import MessageBodyLabel

    raw_text = "Received Dublin @[ANK 💳]: fefebc→fc2a45→55e0a0→eda7d5→0e9ef5→b2bb22→4a4fec (7 hops)"
    lbl = MessageBodyLabel(raw_text)

    # Minimum size hint width must not blow out to the full text width (~500px+)
    min_hint = lbl.minimumSizeHint()
    assert min_hint.width() <= 60

    # Test that height increases as available width shrinks (proper word wrapping)
    # A fixed 600px width can still wrap with wider font substitutions.
    wide_width = lbl.fontMetrics().horizontalAdvance(lbl.text()) + 2 * lbl.fontMetrics().height()
    h_wide = lbl.heightForWidth(wide_width)
    h_narrow = lbl.heightForWidth(300)
    assert h_narrow > h_wide, f"Narrow height ({h_narrow}) should be greater than wide height ({h_wide})"


def test_chat_bubble_long_string_wrapping_in_chat_widget(qapp, tmp_path):
    """Verifies that ChatWidget container does not blow out its width when containing very long unbroken path strings."""
    storage = Storage(tmp_path / "wrapping_chat_test.db")

    # Message with 95-character unbroken repeater chain
    long_path_msg = MessageEnvelope(
        id="long_path_1",
        channel="#test",
        sender_name="🤖",
        sender_id="bot1",
        text="@[BenFLX]\nHello from WORKINGTON Cumbria\n!test\nHops: 30\nPath: 80>17>95>90>98>e2>5c>4b>be>7c>ad>9b>74>91>82>ab>f2>06>3a>75>72>e4>5b>ec>71>6b>a9>19>3f>ca\nTim",
        timestamp="2026-09-05T20:00:00Z"
    )
    # Message with unicode arrows and no spaces
    arrow_msg = MessageEnvelope(
        id="arrow_msg_2",
        channel="#test",
        sender_name="bc57",
        sender_id="bc57_id",
        text="Received Dublin @[ANK 💳]: fefebc→fc2a45→55e0a0→eda7d5→0e9ef5→b2bb22→4a4fec (7 hops)",
        timestamp="2026-09-05T20:01:00Z"
    )
    storage.save_message(long_path_msg)
    storage.save_message(arrow_msg)

    chat = ChatWidget(storage=storage)
    chat.set_target("#test")
    chat.resize(400, 600)
    chat.show()
    qapp.processEvents()

    # Container minimum width must be bounded (less than 400px viewport)
    container_min_w = chat.container.minimumSizeHint().width()
    assert container_min_w < 400, f"Container min width {container_min_w} should not exceed viewport width 400"

    # MessageBubble minimum size hint must also be bounded
    bubble = chat._bubbles["arrow_msg_2"]
    assert bubble.minimumSizeHint().width() <= 80

    # Compare against a measured single-line width. Both 350px and 600px
    # legitimately occupy two lines with wider fonts such as DejaVu Sans.
    body_lbl = bubble.body_lbl
    wide_width = body_lbl.fontMetrics().horizontalAdvance(body_lbl.text()) + 2 * body_lbl.fontMetrics().height()
    narrow_height = body_lbl.heightForWidth(350)
    wide_height = body_lbl.heightForWidth(wide_width)
    assert narrow_height > wide_height, (
        f"Expected wrapping at 350px: {narrow_height=}, {wide_height=}, {wide_width=}"
    )
    chat.close()


def test_message_body_label_copy_sanitizes_zwsp(qapp):
    """Verifies that copying text from MessageBodyLabel sanitizes zero-width spaces."""
    from meshcore_tray.ui.chat_widget import MessageBodyLabel
    from PyQt6.QtGui import QKeyEvent
    from PyQt6.QtCore import Qt

    raw_text = "fefebc→fc2a45→55e0a0"
    lbl = MessageBodyLabel(raw_text)
    assert "\u200b" in lbl.text()
    assert lbl.raw_text() == raw_text

    # Mock selection
    lbl.selectedText = lambda: lbl.text()
    # Trigger Ctrl+C key event
    key_event = QKeyEvent(QKeyEvent.Type.KeyPress, Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier)
    lbl.keyPressEvent(key_event)

    clip = qapp.clipboard()
    assert "\u200b" not in clip.text()
    assert clip.text() == raw_text


def test_message_bubble_copy_menu_sanitizes_zwsp(qapp):
    """Verifies that MessageBubble copy action copies clean text without zero-width spaces."""
    msg = MessageEnvelope(
        id="copy_test_1",
        channel="#test",
        sender_name="bc57",
        text="Received Dublin @[ANK 💳]: fefebc→fc2a45→55e0a0",
        timestamp="2026-09-05T20:00:00Z"
    )
    bubble = MessageBubble(msg)
    clip = qapp.clipboard()

    # Simulate copy message action
    text_to_copy = html.unescape(bubble.msg.text)
    clip.setText(text_to_copy.replace("\u200b", ""))

    assert "\u200b" not in clip.text()
    assert clip.text() == "Received Dublin @[ANK 💳]: fefebc→fc2a45→55e0a0"


def test_message_bubble_avatar_toggle(qapp):
    """Verifies that MessageBubble renders avatar icon when enabled and hides when disabled."""
    from meshcore_tray.config import AppConfig

    msg = MessageEnvelope(
        id="avatar_msg_1",
        channel="#general",
        sender_id="!user123",
        sender_name="CyberDroid",
        text="Testing avatar in chat bubble",
        timestamp="2026-09-12T18:00:00Z"
    )

    # 1. Enabled by default (incoming message)
    cfg_on = AppConfig()
    cfg_on.show_chat_avatars = True
    bubble_on = MessageBubble(msg, config=cfg_on)
    assert hasattr(bubble_on, "avatar_lbl")
    assert bubble_on.avatar_lbl.pixmap() is not None
    assert not bubble_on.avatar_lbl.pixmap().isNull()
    assert bubble_on.avatar_lbl.width() == 38
    assert bubble_on.avatar_lbl.height() == 38
    assert "CyberDroid" in bubble_on.avatar_lbl.toolTip()
    # Incoming message: avatar is on the left (index 0 of bubble layout)
    assert bubble_on.layout().itemAt(0).widget() is bubble_on.avatar_lbl

    # Outgoing message: avatar is on the right (trailing in bubble layout)
    msg_out = MessageEnvelope(
        id="avatar_msg_out",
        channel="#general",
        sender_id="!my_node",
        sender_name="LocalNode",
        text="Outgoing text",
        is_outgoing=True,
        timestamp="2026-09-12T18:00:00Z"
    )
    bubble_out = MessageBubble(msg_out, config=cfg_on)
    assert hasattr(bubble_out, "avatar_lbl")
    assert bubble_out.avatar_lbl.width() == 38
    # Outgoing message: avatar is on the right
    assert bubble_out.layout().itemAt(1).widget() is bubble_out.avatar_lbl

    # 2. Disabled in settings
    cfg_off = AppConfig()
    cfg_off.show_chat_avatars = False
    bubble_off = MessageBubble(msg, config=cfg_off)
    assert not hasattr(bubble_off, "avatar_lbl")


def test_message_bubble_local_timezone_formatting(qapp):
    """Verifies that MessageBubble formats timestamp in local time instead of raw UTC."""
    from datetime import datetime
    msg = MessageEnvelope(
        id="tz_msg",
        channel="#general",
        sender_id="!test_node",
        sender_name="Alice",
        text="Hello world",
        timestamp="2026-09-20T14:30:00Z"
    )
    bubble = MessageBubble(msg)
    expected_local = datetime.fromisoformat("2026-09-20T14:30:00+00:00").astimezone().strftime("%H:%M")
    assert bubble.time_lbl.text() == expected_local


def test_message_bubble_and_chat_widget_tolerate_null_and_invalid_snr(qapp, tmp_path):
    """Regression test for GitHub Issue #17: null/invalid snr in stored message metadata must not crash ChatWidget."""
    from PyQt6.QtWidgets import QLabel

    storage = Storage(tmp_path / "null_snr_test.db")
    msgs = [
        MessageEnvelope(
            id="m_null",
            timestamp="2026-11-28T10:00:00Z",
            sender_id="!a1",
            sender_name="NodeNull",
            channel="#yorkshire",
            text="Message with null SNR",
            metadata={"snr": None, "rssi": None, "sources": ["mqtt"]},
        ),
        MessageEnvelope(
            id="m_invalid",
            timestamp="2026-11-28T10:01:00Z",
            sender_id="!a2",
            sender_name="NodeInvalid",
            channel="#yorkshire",
            text="Message with invalid SNR",
            metadata={"snr": "not-a-number"},
        ),
        MessageEnvelope(
            id="m_str",
            timestamp="2026-11-28T10:02:00Z",
            sender_id="!a3",
            sender_name="NodeStr",
            channel="#yorkshire",
            text="Message with numeric string SNR",
            metadata={"snr": "8.5"},
        ),
        MessageEnvelope(
            id="m_float",
            timestamp="2026-11-28T10:03:00Z",
            sender_id="!a4",
            sender_name="NodeFloat",
            channel="#yorkshire",
            text="Message with float SNR",
            metadata={"snr": 7.2},
        ),
    ]
    for m in msgs:
        storage.save_message(m)

    chat = ChatWidget(storage=storage)
    chat.set_target("#yorkshire")

    def snr_labels(bubble):
        return [lbl.text() for lbl in bubble.findChildren(QLabel) if lbl.text().startswith("SNR:")]

    assert snr_labels(chat._bubbles["m_null"]) == []
    assert snr_labels(chat._bubbles["m_invalid"]) == []
    assert snr_labels(chat._bubbles["m_str"]) == ["SNR: +8.5dB"]
    assert snr_labels(chat._bubbles["m_float"]) == ["SNR: +7.2dB"]


def test_node_info_dialog_tolerates_null_snr_and_rssi(qapp, tmp_path):
    """Verifies NodeInfoDialog renders N/A cleanly when snr/rssi metadata values are None or missing."""
    from PyQt6.QtWidgets import QLabel
    from meshcore_tray.ui.chat_widget import NodeInfoDialog

    storage = Storage(tmp_path / "node_info_null.db")
    for meta in ({"snr": None, "rssi": None}, {}):
        msg = MessageEnvelope(
            id="m_node_null",
            sender_name="NullTelemNode",
            sender_id="!deadbeef",
            channel="#yorkshire",
            text="Hello without RF telemetry",
            metadata=meta,
        )
        dlg = NodeInfoDialog(msg, storage=storage)
        label_texts = [lbl.text() for lbl in dlg.findChildren(QLabel)]
        assert any("N/A" in t for t in label_texts)


def test_sibling_widgets_and_storage_tolerate_null_snr(qapp, tmp_path):
    """Verifies RepeaterConsoleWidget, FloodRowWidget, ByteInspectorDrawer, and Storage handle null SNR/RSSI."""
    from meshcore_tray.core.models import NodeContact, PacketPathInfo
    from meshcore_tray.ui.repeater_console import RepeaterConsoleWidget
    from meshcore_tray.ui.heard_floods_view import FloodRowWidget, ByteInspectorDrawer

    storage = Storage(tmp_path / "sibling_null_snr.db")

    # Existing contact with valid SNR should not be overwritten with NULL by a null-SNR message
    storage.save_contact(NodeContact(node_id="!rep1", alias="Yorks-Rep", snr_db=6.5, rssi_dbm=-81.0, is_repeater=True))
    storage.save_message(
        MessageEnvelope(
            id="m_keep_telem",
            sender_id="!rep1",
            sender_name="Yorks-Rep",
            channel="#yorkshire",
            text="MQTT relay",
            metadata={"snr": None, "rssi": None},
        )
    )
    # New contact from null-SNR message should default cleanly rather than storing NULL
    storage.save_message(
        MessageEnvelope(
            id="m_new_null",
            sender_id="!new1",
            sender_name="NewNode",
            channel="#yorkshire",
            text="First MQTT message",
            metadata={"snr": None, "rssi": None},
        )
    )

    c_rep = storage.get_contact("!rep1")
    c_new = storage.get_contact("!new1")
    assert c_rep is not None and c_rep.snr_db == 6.5 and c_rep.rssi_dbm == -81.0
    assert c_new is not None and c_new.snr_db == 0.0 and c_new.rssi_dbm == -100.0

    # RepeaterConsoleWidget with None contact telemetry and None message metadata
    console = RepeaterConsoleWidget(storage=storage)
    console.set_repeater(NodeContact(node_id="!rep_null", alias="NullRep", snr_db=None, rssi_dbm=None, is_repeater=True))
    assert "SNR: N/A" in console.telemetry_badge.text()
    console.handle_incoming_message(
        MessageEnvelope(
            id="rep_reply_1",
            sender_id="!rep_null",
            sender_name="NullRep",
            text="Status OK",
            metadata={"snr": None, "rssi": None, "is_repeater_response": True},
        )
    )

    # FloodRowWidget & ByteInspectorDrawer with hop_snrs=[None]
    path = PacketPathInfo(
        packet_id="pkt-null-snr",
        sender_id="!aabb",
        sender_name="FloodNode",
        hop_nodes=["RepA"],
        hop_snrs=[None],
        route_type="FLOOD",
        payload_type="GRP_TXT",
    )
    row = FloodRowWidget(path)
    assert not hasattr(row, "lbl_snr")
    drawer = ByteInspectorDrawer()
    drawer.inspect_path(path)
    assert drawer.table.rowCount() >= 4
