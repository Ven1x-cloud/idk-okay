#!/usr/bin/env python3
"""Bevries (suspend) en hervat (resume) Windows-processen.

Werking: gebruikt de Windows API SuspendThread / ResumeThread. Een thread
hangt op DRAKTE waar hij toen was (de instruction pointer), en komt later
in één keer weer tot leven. Downloads/uploads die op I/O wachten kunnen
onvoorspelbaar reageren — gebruik dit voor CPU-kroppen of tests, en
wijk naar een cold restart (shutdown /r /t 0) als een proces echt vastzit.

Gebruik:
    python freeze_tool.py list
    python freeze_tool.py suspend < naam | pid >
    python freeze_tool.py resume  < naam | pid >

voorbeelden:
    python freeze_tool.py suspend chrome
    python freeze_tool.py resume  1234
    python freeze_tool.py list
"""
import sys

if sys.platform != "win32":
    print("❌ Dit is een Windows-tool (gebruik op een Windows-laptop).")
    sys.exit(1)

import ctypes
from ctypes import wintypes

# ---- Windows API constants / wrappers ----
PROCESS_ALL_ACCESS = 0x1F0FFF
TH32CS_SNAPTHREAD = 0x00000002

kernel32 = ctypes.windll.kernel32

# OpenProcess
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]

# SuspendThread / ResumeThread
kernel32.SuspendThread.restype = wintypes.DWORD
kernel32.SuspendThread.argtypes = [wintypes.HANDLE]
kernel32.ResumeThread.restype = wintypes.DWORD
kernel32.ResumeThread.argtypes = [wintypes.HANDLE]

# CreateToolhelp32Snapshot
kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]


class THREADENTRY32(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("dwThreadId", wintypes.DWORD),
        ("th32OwnerProcessId", wintypes.DWORD),
        ("th32BasePriority", wintypes.LONG),
        ("dwThreadState", wintypes.DWORD),
        ("dwWaitInstruction", wintypes.DWORD),
        ("bInherited", wintypes.BYTE),
    ]


kernel32.Thread32First.restype = wintypes.BOOL
kernel32.Thread32First.argtypes = [wintypes.HANDLE, ctypes.POINTER(THREADENTRY32)]
kernel32.Thread32Next.restype = wintypes.BOOL
kernel32.Thread32Next.argtypes = [wintypes.HANDLE, ctypes.POINTER(THREADENTRY32)]


def _pids_by_name(name: str) -> list:
    """Alle PIDs met deze procesnaam (Process32First/Next)."""
    TH32CS_SNAPPROCESS = 0x00000002
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE

    class PROCESSENTRY32(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.CHAR * 260),
        ]

    kernel32.Process32First.restype = wintypes.BOOL
    kernel32.Process32First.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32)]
    kernel32.Process32Next.restype = wintypes.BOOL
    kernel32.Process32Next.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32)]

    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snap == wintypes.HANDLE(-1).value:
        raise RuntimeError("Kan proces-snapshot niet maken.")
    entry = PROCESSENTRY32()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32)
    out = []
    target = name.lower().strip()
    if not kernel32.Process32First(snap, ctypes.byref(entry)):
        kernel32.CloseHandle(snap)
        return out
    while True:
        exe = entry.szExeFile.decode("utf-8", errors="replace").lower()
        if target in exe:
            out.append(entry.th32ProcessID)
        if not kernel32.Process32Next(snap, ctypes.byref(entry)):
            break
    kernel32.CloseHandle(snap)
    return out


def _suspend_pid(pid: int) -> int:
    """Hang alle threads van pid op. Retourneert aantal threads."""
    handle = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
    if not handle:
        raise RuntimeError(f"Kan proces {pid} niet openen (rechten?).")
    count = 0
    # Enumerate threads van DIT proces via snapshot filtering
    TH32CS_SNAPTHREAD = 0x00000002
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0)
    if snap == wintypes.HANDLE(-1).value:
        kernel32.CloseHandle(handle)
        raise RuntimeError("Kan thread-snapshot niet maken.")
    entry = THREADENTRY32()
    entry.dwSize = ctypes.sizeof(THREADENTRY32)
    if kernel32.Thread32First(snap, ctypes.byref(entry)):
        while True:
            if entry.th32OwnerProcessId == pid:
                th = kernel32.OpenThread(0x001F03FF, False, entry.dwThreadId)
                if th:
                    kernel32.SuspendThread(th)
                    kernel32.CloseHandle(th)
                    count += 1
            if not kernel32.Thread32Next(snap, ctypes.byref(entry)):
                break
    kernel32.CloseHandle(snap)
    kernel32.CloseHandle(handle)
    return count


def _resume_pid(pid: int) -> int:
    """Hervat alle threads van pid. Retourneert aantal threads."""
    handle = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
    if not handle:
        raise RuntimeError(f"Kan proces {pid} niet openen (rechten?).")
    count = 0
    TH32CS_SNAPTHREAD = 0x00000002
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0)
    if snap == wintypes.HANDLE(-1).value:
        kernel32.CloseHandle(handle)
        raise RuntimeError("Kan thread-snapshot niet maken.")
    entry = THREADENTRY32()
    entry.dwSize = ctypes.sizeof(THREADENTRY32)
    if kernel32.Thread32First(snap, ctypes.byref(entry)):
        while True:
            if entry.th32OwnerProcessId == pid:
                th = kernel32.OpenThread(0x001F03FF, False, entry.dwThreadId)
                if th:
                    kernel32.ResumeThread(th)
                    kernel32.CloseHandle(th)
                    count += 1
            if not kernel32.Thread32Next(snap, ctypes.byref(entry)):
                break
    kernel32.CloseHandle(snap)
    kernel32.CloseHandle(handle)
    return count


def cmd_list():
    """Print een procesoverzicht (naam + pid)."""
    TH32CS_SNAPPROCESS = 0x00000002

    class PROCESSENTRY32(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.CHAR * 260),
        ]

    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    entry = PROCESSENTRY32()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32)
    print(f"{'PID':>8}  {'Threads':>7}  Proces")
    print("-" * 50)
    if kernel32.Process32First(snap, ctypes.byref(entry)):
        while True:
            exe = entry.szExeFile.decode("utf-8", errors="replace")
            print(f"{entry.th32ProcessID:>8}  {entry.cntThreads:>7}  {exe}")
            if not kernel32.Process32Next(snap, ctypes.byref(entry)):
                break
    kernel32.CloseHandle(snap)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = argv[1].lower()
    if cmd == "list":
        cmd_list()
        return
    if cmd in ("suspend", "freeze") and len(argv) >= 3:
        target = argv[2]
        pids = [int(target)] if target.isdigit() else _pids_by_name(target)
        if not pids:
            print(f"❌ Geen proces gevonden voor '{target}'.")
            sys.exit(1)
        for pid in pids:
            n = _suspend_pid(pid)
            print(f"🧊 Bevroren: {target} (pid {pid}) — {n} threads opgeschort.")
        return
    if cmd in ("resume", "unfreeze") and len(argv) >= 3:
        target = argv[2]
        pids = [int(target)] if target.isdigit() else _pids_by_name(target)
        if not pids:
            print(f"❌ Geen proces gevonden voor '{target}'.")
            sys.exit(1)
        for pid in pids:
            n = _resume_pid(pid)
            print(f"🔄 Hervat: {target} (pid {pid}) — {n} threads hervat.")
        return
    print(__doc__)
    sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)
