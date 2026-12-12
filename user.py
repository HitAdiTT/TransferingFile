# ---------------------------------
# user.py
# Stores the currently logged-in user
# ---------------------------------

_current_uid = None


def set_uid(uid):
    """
    Store the UID of the currently logged-in user.
    """
    global _current_uid
    _current_uid = uid


def get_uid():
    """
    Return the UID of the currently logged-in user.
    """
    return _current_uid


def is_logged_in():
    """
    Returns True if a user is logged in.
    """
    return _current_uid is not None


def logout():
    """
    Clear the current user.
    """
    global _current_uid
    _current_uid = None


def update_uid(new_uid):
    """
    Update the UID of the current user.
    """
    global _current_uid
    _current_uid = new_uid