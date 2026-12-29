from flask import Blueprint, jsonify, request

from app.services.featured_team_service import (
    get_featured_teams,
    get_featured_team_detail,
    get_featured_team_by_code,
)


featured_teams_bp = Blueprint(
    "featured_teams",
    __name__,
)


@featured_teams_bp.get("/featured-teams")
def featured_team_list():
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)

        if page < 1:
            return jsonify({
                "status": "error",
                "message": "page must be greater than 0",
            }), 400

        if per_page < 1 or per_page > 100:
            return jsonify({
                "status": "error",
                "message": "per_page must be between 1 and 100",
            }), 400

        sort = request.args.get("sort", "title")
        order = request.args.get("order", "asc").lower()

        if sort not in ("title", "created_at", "id"):
            return jsonify({
                "status": "error",
                "message": "Invalid sort field",
            }), 400

        if order not in ("asc", "desc"):
            return jsonify({
                "status": "error",
                "message": "order must be asc or desc",
            }), 400

        result = get_featured_teams(
            page=page,
            per_page=per_page,
            search=request.args.get("search"),
            sort=sort,
            order=order,
        )

        return jsonify({
            "status": "success",
            "data": result,
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve featured teams",
        }), 500


@featured_teams_bp.get("/featured-teams/code/<string:code>")
def featured_team_by_code(code):
    try:
        team = get_featured_team_by_code(code)

        if team is None:
            return jsonify({
                "status": "error",
                "message": "Featured team not found",
            }), 404

        return jsonify({
            "status": "success",
            "data": team,
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve featured team",
        }), 500


@featured_teams_bp.get("/featured-teams/<int:team_id>")
def featured_team_detail(team_id):
    try:
        team = get_featured_team_detail(team_id)

        if team is None:
            return jsonify({
                "status": "error",
                "message": "Featured team not found",
            }), 404

        return jsonify({
            "status": "success",
            "data": team,
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve featured team",
        }), 500