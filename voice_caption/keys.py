"""API keys live in Windows Credential Manager, never in settings.json."""
import sys

NOT_FOUND = 1168
_memory = {}  # Other systems are for development only: keys last until the app closes.


def _windows(action, *args):
    from win32ctypes.pywin32 import pywintypes, win32cred
    try:
        return getattr(win32cred, action)(*args)
    except pywintypes.error as exc:
        if exc.winerror == NOT_FOUND:
            return None
        raise OSError(f"Windows 자격 증명 관리자 오류 (코드 {exc.winerror})") from None


def load(service):
    if sys.platform != "win32":
        return _memory.get(service, "")
    found = _windows("CredRead", f"VoiceCaption/{service}", 1)
    return found["CredentialBlob"].decode("utf-16-le") if found else ""


def save(service, key):
    """An empty key deletes the stored one."""
    key = key.strip()
    if any(not "!" <= character <= "~" for character in key):
        raise ValueError("API 키에 공백이나 한글이 섞여 있습니다. 키만 다시 복사해 넣으세요.")
    if sys.platform != "win32":
        _memory[service] = key
    elif key:
        _windows("CredWrite", {"Type": 1, "TargetName": f"VoiceCaption/{service}", "UserName": service,
                               "CredentialBlob": key, "Persist": 2})  # generic, this PC only
    else:
        _windows("CredDelete", f"VoiceCaption/{service}", 1)
