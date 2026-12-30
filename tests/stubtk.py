"""Stub-tkinter voor logische testen van app/gui.py in een sandbox zonder Tk."""
import sys, types

class _Widget:
    _counter = 0
    def __init__(self, master=None, **kw):
        _Widget._counter += 1
        self._id = _Widget._counter
        self.master = master
        self.kw = dict(kw)
        self._children = []
        self._packed = False
        self._state = "normal"
        if master is not None and hasattr(master, "_children"):
            master._children.append(self)
    def pack(self, **kw): self._packed = True
    def place(self, **kw): self._packed = True
    def pack_forget(self): self._packed = False
    def pack_propagate(self, *a, **k): pass
    def grid(self, **kw): self._packed = True
    def configure(self, **kw): self.kw.update(kw)
    config = configure
    def bind(self, ev, fn): self.kw.setdefault("_binds", {})[ev] = fn
    def set(self, *a, **k): pass
    def title(self, t): self.kw["_title"] = t
    def winfo_children(self): return list(self._children)
    def winfo_width(self): return 1280
    def winfo_height(self): return 820
    def winfo_screenwidth(self): return 1920
    def winfo_screenheight(self): return 1080
    def destroy(self):
        self._destroyed = True
        fn = self.kw.get("_binds", {}).get("<Destroy>")
        if fn:
            try:
                fn(self)
            except Exception:
                pass

class _Frame(_Widget):
    pass

class _Label(_Widget):
    pass

class _Button(_Widget):
    pass

class _Entry(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self._val = kw.get("text", "") or ""
    def get(self): return self._val
    def insert(self, idx, val): self._val = (self._val[:idx] + str(val) + self._val[idx:])
    def delete(self, a, b=None):
        if b is None or b == "end":
            self._val = ""
        else:
            self._val = self._val[:a] + self._val[int(b):]

class _Text(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self._content = ""
        self._tags = {}
    def insert(self, idx, val, tag=None):
        self._content += str(val)
        if tag: self._tags.setdefault(tag, True)
    def delete(self, a, b=None):
        if b is None or b == "end":
            self._content = ""
        else:
            self._content = self._content[:int(a)] + self._content[int(b):]
    def see(self, idx): pass
    def tag_configure(self, tag, **kw): self._tags[tag] = kw
    def get(self, a=None, b=None): return self._content
    def yview(self, *a): return (0.0, 1.0)

class _Canvas(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self._items = {}
        self._next = 1
    def create_rectangle(self, *a, **kw): i = self._next; self._next += 1; self._items[i] = ("rect", a, kw); return i
    create_oval = create_rectangle
    create_line = create_rectangle
    create_text = create_rectangle
    def delete(self, i): self._items.pop(i, None)

class _Toplevel(_Widget):
    def overrideredirect(self, *a): pass
    def attributes(self, *a, **k): pass
    def geometry(self, g): self.kw["_geom"] = g

class _StringVar:
    def __init__(self, master=None, value=None): self._v = value or ""
    def get(self): return self._v
    def set(self, v): self._v = v

class _Root(_Widget):
    def __init__(self):
        super().__init__()
        self._after = []
    def title(self, t): self.kw["_title"] = t
    def geometry(self, g): self.kw["_geom"] = g
    def after(self, delay, fn, *a):
        self._after.append((delay, fn, a))
        return len(self._after)
    def mainloop(self): pass
    def drain(self, max_rounds=20):
        n = 0
        while self._after and n < max_rounds:
            delay, fn, a = self._after.pop(0)
            fn(*a)
            n += 1
        return n

class _Ttk:
    class Combobox(_Widget):
        def set(self, v): self.kw["_val"] = v
        def get(self): return self.kw.get("_val", "")

def build():
    tk = types.ModuleType("tkinter")
    ttk = types.ModuleType("tkinter.ttk")
    mb = types.ModuleType("tkinter.messagebox")
    for name, cls in [("Frame", _Frame), ("Label", _Label), ("Button", _Button),
                      ("Entry", _Entry), ("Text", _Text), ("Canvas", _Canvas),
                      ("Toplevel", _Toplevel), ("Scrollbar", _Widget)]:
        setattr(tk, name, cls)
    tk.StringVar = _StringVar
    tk.Tk = _Root
    # constants
    tk.END = "end"
    tk.WORD = "word"
    tk.X = "x"
    tk.Y = "y"
    tk.BOTH = "both"
    tk.TOP = "top"
    tk.LEFT = "left"
    tk.RIGHT = "right"
    tk.BOTTOM = "bottom"
    tk.FLAT = "flat"
    tk.NORMAL = "normal"
    tk.DISABLED = "disabled"
    tk.VERTICAL = "vertical"
    tk.HORIZONTAL = "horizontal"
    tk.TclError = Exception
    ttk.Combobox = _Ttk.Combobox
    tk.ttk = ttk
    tk.messagebox = mb
    sys.modules["tkinter"] = tk
    sys.modules["tkinter.ttk"] = ttk
    sys.modules["tkinter.messagebox"] = mb
    return tk
