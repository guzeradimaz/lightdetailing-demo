from datetime import datetime, timedelta

from ld_bot.db import DB, FIRST_LEAD_ID, FIRST_ORDER_NO


def test_order_lifecycle_and_reminder(tmp_path):
    db = DB(tmp_path / "d.db")
    lead = db.add_lead(source="bot", kind="work", name="Алексей", phone="+375291234567", user_id=5, car="Belgee X50",
                       cls="C", packages=["risk"])
    assert lead["id"] == FIRST_LEAD_ID and lead["packages"] == ["risk"]
    o = db.add_order("Belgee X50", 5, True, lead["id"])
    assert o["no"] == FIRST_ORDER_NO and o["done"] == 0
    assert db.add_media(o["no"], 0, "photo", "f1") == 1
    assert db.add_media(o["no"], 0, "video", "v1") == 2
    assert [m["kind"] for m in db.media(o["no"], 0)] == ["photo", "video"]
    t0 = datetime(2026, 12, 4, 12, 0)
    for _ in range(5):
        o = db.advance(o["no"], 90, t0)
    assert o["done"] == 5 and o["remind_at"].startswith("2027-03-04")
    assert db.active_orders() == []
    assert db.due_reminders(t0 + timedelta(days=89)) == []
    assert [x["no"] for x in db.due_reminders(t0 + timedelta(days=91))] == [o["no"]]
    db.mark_reminded(o["no"])
    assert db.due_reminders(t0 + timedelta(days=91)) == []
    assert db.force_reminders(5) == 1 and len(db.due_reminders()) == 1


def test_demo_admin_and_reset(tmp_path):
    db = DB(tmp_path / "d.db")
    db.set_demo_admin(7, True)
    assert db.is_demo_admin(7) and db.demo_admins() == [7]
    o = db.add_order("X", 7)
    db.add_media(o["no"], 0, "photo", "f")
    db.add_lead(source="bot", kind="work", name="Ян", phone="+375", user_id=7)
    db.reset_user(7)
    assert not db.is_demo_admin(7) and db.orders_of(7) == [] and db.open_leads() == []
