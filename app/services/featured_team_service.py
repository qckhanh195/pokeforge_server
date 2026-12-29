from app.repositories.featured_team_repository import (
    FeaturedTeamRepository,
)


def serialize_featured_team(team, include_raw_text=False):
    data = {
        "id": team.id,
        "title": team.title,
        "rental_code": team.rental_code,
        "author_links": team.author_links or [],
        "image_alts": team.image_alts or [],
        "source": team.source,
        "created_at": (
            team.created_at.isoformat()
            if team.created_at else None
        ),
        "updated_at": (
            team.updated_at.isoformat()
            if team.updated_at else None
        ),
    }

    if include_raw_text:
        data["raw_text"] = team.raw_text

    return data


def get_featured_teams(
    page=1,
    per_page=20,
    search=None,
    sort="title",
    order="asc",
):
    pagination = FeaturedTeamRepository.get_all(
        page=page,
        per_page=per_page,
        search=search,
        sort=sort,
        order=order,
    )

    return {
        "items": [
            serialize_featured_team(team)
            for team in pagination.items
        ],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }


def get_featured_team_detail(team_id):
    team = FeaturedTeamRepository.get_by_id(team_id)

    if team is None:
        return None

    return serialize_featured_team(
        team,
        include_raw_text=True,
    )


def get_featured_team_by_code(rental_code):
    team = FeaturedTeamRepository.get_by_code(rental_code)

    if team is None:
        return None

    return serialize_featured_team(
        team,
        include_raw_text=True,
    )