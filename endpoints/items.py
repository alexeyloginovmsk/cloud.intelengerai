from flask import request, redirect, url_for, abort
from flask_login import login_required, current_user
from extensions import db
from models import WorkspaceItem

KINDS = {"projects": "project", "brands": "brand", "calendar": "draft", "editor": "document", "library": "text"}


def register_item_routes(app):
    @app.context_processor
    def item_context():
        def items_for(section, preview):
            if preview or section not in KINDS:
                return []
            return db.session.execute(db.select(WorkspaceItem).filter_by(
                user_id=current_user.id, kind=KINDS[section]).order_by(WorkspaceItem.id.desc()).limit(100)).scalars().all()
        return {"items_for": items_for}

    @app.post("/workspace/items/<section>")
    @login_required
    def create_item(section):
        if section not in KINDS or section == "library":
            abort(404)
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        if not 1 <= len(title) <= 160 or len(body) > 20000:
            abort(400)
        db.session.add(WorkspaceItem(user_id=current_user.id, kind=KINDS[section], title=title, body=body))
        db.session.commit()
        return redirect(url_for("workspace", section=section), code=303)

    @app.post("/workspace/items/<section>/<int:item_id>/delete")
    @login_required
    def delete_item(section, item_id):
        if section not in KINDS:
            abort(404)
        item = db.session.execute(db.select(WorkspaceItem).filter_by(
            id=item_id, user_id=current_user.id, kind=KINDS[section])).scalar_one_or_none()
        if item is None:
            abort(404)
        db.session.delete(item)
        db.session.commit()
        return redirect(url_for("workspace", section=section), code=303)

    @app.post("/workspace/items/<section>/<int:item_id>/edit")
    @login_required
    def edit_item(section, item_id):
        if section not in KINDS:
            abort(404)
        item = db.session.execute(db.select(WorkspaceItem).filter_by(
            id=item_id, user_id=current_user.id, kind=KINDS[section])).scalar_one_or_none()
        if item is None:
            abort(404)
        title, body = request.form.get("title", "").strip(), request.form.get("body", "").strip()
        if not 1 <= len(title) <= 160 or len(body) > 20000:
            abort(400)
        item.title, item.body = title, body
        db.session.commit()
        return redirect(url_for("workspace", section=section), code=303)
