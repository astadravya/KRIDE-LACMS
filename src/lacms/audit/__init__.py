"""Append-only business audit history (v1.1 §3.17, §10).

Call :func:`lacms.audit.service.record` for every create, update, submit,
approve, reject, return, reverse, import, login and logout action.
"""
