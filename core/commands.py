from datetime import datetime
import platform


def get_current_time():

    now = datetime.now()

    return now.strftime("%I:%M %p")


def get_system_info():

    info = {
        "operating_system": platform.system(),
        "version": platform.release(),
        "processor": platform.processor()
    }

    return info


TOOLS = {
    "get_current_time": get_current_time,
    "get_system_info": get_system_info
}


def execute_tool(tool_name):

    if tool_name not in TOOLS:
        return "This tool is not available."

    result = TOOLS[tool_name]()

    return result