
class PermissionManager:

    def __init__(self):

        # Actions JARVIS can perform directly
        self.allowed_actions = {

            "open_app",
            "search_files",
            "read_selected_file",
            "list_files",
            "navigate_folder",
            "system_status",
            "take_screenshot",

            "create_file",
            "create_folder",
            "rename_file",
            "move_file"
        }

        # Actions requiring explicit confirmation
        self.approval_required = {

            "close_app",
            "delete_file",
            "overwrite_file",
            "execute_command",
            "install_software",
            "change_system_settings",
            "access_camera",
            "access_microphone",
            "send_message"
        }

        # Actions JARVIS must never perform
        self.blocked_actions = {

            "disable_security",
            "steal_credentials",
            "silent_recording",
            "access_password_store",
            "unauthorized_admin_access"
        }

    def check_permission(self, action):

        if action in self.allowed_actions:
            return "allowed"

        if action in self.approval_required:
            return "approval_required"

        if action in self.blocked_actions:
            return "blocked"

        return "unknown"

    def requires_confirmation(self, action):

        return self.check_permission(action) == "approval_required"

    def is_allowed(self, action):

        return self.check_permission(action) == "allowed"

    def is_blocked(self, action):

        return self.check_permission(action) == "blocked"


if __name__ == "__main__":

    permissions = PermissionManager()

    test_actions = [
        "open_app",
        "execute_command",
        "create_folder",
        "delete_file",
        "disable_security",
        "unknown_action"
    ]

    for action in test_actions:

        print(
            f"{action}:",
            permissions.check_permission(action)
        )
