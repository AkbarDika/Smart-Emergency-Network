from collections import UserDict
import json
import os

class SharedDict(UserDict):
    def __init__(self, filepath):
        self.filepath = filepath
        super().__init__()
        self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    data = json.load(f)
                    self.data.clear()
                    self.data.update(data)
            except Exception:
                pass

    def _save(self):
        try:
            with open(self.filepath, 'w') as f:
                json.dump(self.data, f, indent=4)
        except Exception:
            pass

    def __setitem__(self, key, value):
        self._load()
        super().__setitem__(key, value)
        self._save()

    def __getitem__(self, key):
        self._load()
        return super().__getitem__(key)

    def __delitem__(self, key):
        self._load()
        super().__delitem__(key)
        self._save()

    def keys(self):
        self._load()
        return self.data.keys()

    def values(self):
        self._load()
        return self.data.values()

    def items(self):
        self._load()
        return self.data.items()

    def __len__(self):
        self._load()
        return len(self.data)

    def __contains__(self, key):
        self._load()
        return key in self.data

    def __iter__(self):
        self._load()
        return iter(self.data)

    def __repr__(self):
        self._load()
        return repr(self.data)

    def get(self, key, default=None):
        self._load()
        return self.data.get(key, default)

    def clear(self):
        self.data.clear()
        self._save()

    def update(self, *args, **kwargs):
        self._load()
        self.data.update(*args, **kwargs)
        self._save()

# Path to the shared JSON file
json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nodes_data.json')
nodes_data = SharedDict(json_path)