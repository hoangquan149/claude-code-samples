import sqlite3

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse

from app.auth import ROLE_TREASURER, User, get_current_user, require_role
from app.dates import today
from app.db import get_db
from app.services.csv_import import import_members, parse_members_csv
from app.services.members import (
    MemberError,
    create_member,
    get_member,
    mark_left,
    member_dues_summary,
    search_members,
)
from app.templating import flash, render

router = APIRouter(prefix="/members")


@router.get("")
def member_list(
    request: Request,
    q: str = "",
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    members = search_members(conn, q)
    return render(request, "members/list.html", {"members": members, "q": q}, user=user)


@router.get("/new")
def new_member_form(request: Request, user: User = Depends(get_current_user)):
    require_role(user, ROLE_TREASURER)
    form = {"full_name": "", "student_code": "", "joined_on": today().isoformat()}
    return render(request, "members/new.html", {"form": form}, user=user)


@router.post("/new")
def new_member(
    request: Request,
    full_name: str = Form(""),
    student_code: str = Form(""),
    joined_on: str = Form(""),
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    require_role(user, ROLE_TREASURER)
    try:
        member = create_member(conn, full_name, student_code, joined_on)
    except MemberError as exc:
        form = {"full_name": full_name, "student_code": student_code, "joined_on": joined_on}
        return render(
            request, "members/new.html", {"form": form, "error": str(exc)}, status_code=400, user=user
        )
    flash(request, f"Đã thêm thành viên {member.full_name}.")
    return RedirectResponse(f"/members/{member.id}", status_code=303)


@router.get("/import")
def import_form(request: Request, user: User = Depends(get_current_user)):
    require_role(user, ROLE_TREASURER)
    return render(request, "members/import.html", {}, user=user)


@router.post("/import/preview")
def import_preview(
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    require_role(user, ROLE_TREASURER)
    try:
        noi_dung = file.file.read().decode("utf-8")
    except UnicodeDecodeError:
        return render(
            request,
            "members/import.html",
            {"error": "Tệp phải được lưu ở mã hóa UTF-8."},
            status_code=400,
            user=user,
        )
    ket_qua = parse_members_csv(noi_dung, conn)
    if ket_qua["error"]:
        return render(
            request,
            "members/import.html",
            {"error": ket_qua["error"]},
            status_code=400,
            user=user,
        )
    return render(
        request,
        "members/import_preview.html",
        {"rows": ket_qua["rows"], "noi_dung": noi_dung},
        user=user,
    )


@router.post("/import/confirm")
def import_confirm(
    request: Request,
    noi_dung: str = Form(""),
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    require_role(user, ROLE_TREASURER)
    # Doc lai tu dau thay vi tin vao ban xem truoc: so co the da doi giua
    # luc thu quy bam xem truoc va luc bam xac nhan.
    ket_qua = parse_members_csv(noi_dung, conn)
    if ket_qua["error"]:
        return render(
            request, "members/import.html", {"error": ket_qua["error"]}, status_code=400, user=user
        )
    tom_tat = import_members(conn, ket_qua["rows"])
    flash(request, f"Đã thêm {tom_tat['da_them']} thành viên từ tệp CSV.")
    return RedirectResponse("/members", status_code=303)


@router.get("/{member_id}")
def member_detail(
    request: Request,
    member_id: int,
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    member = get_member(conn, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy thành viên.")
    summary = member_dues_summary(conn, member_id)
    return render(
        request, "members/detail.html", {"member": member, "summary": summary}, user=user
    )


@router.post("/{member_id}/leave")
def member_leave(
    request: Request,
    member_id: int,
    left_on: str = Form(""),
    user: User = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
):
    require_role(user, ROLE_TREASURER)
    try:
        member = mark_left(conn, member_id, left_on or None)
    except (MemberError, ValueError) as exc:
        flash(request, str(exc), "error")
    else:
        flash(request, f"Đã ghi nhận {member.full_name} rời câu lạc bộ.")
    return RedirectResponse(f"/members/{member_id}", status_code=303)
