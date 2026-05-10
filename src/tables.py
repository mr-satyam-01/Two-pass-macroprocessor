class MNT:
    def __init__(self):
        self.table = []
        self.macro_names = set()

    def add(self, name, num_params, mdt_index):
        if name in self.macro_names:
            return False # Duplicate
        self.table.append({
            "index": len(self.table) + 1,
            "name": name,
            "mdt_index": mdt_index
        })
        self.macro_names.add(name)
        return True

    def get_macro(self, name):
        for entry in self.table:
            if entry["name"] == name:
                return entry
        return None

    def clear(self):
        self.table = []
        self.macro_names = set()

class MDT:
    def __init__(self):
        self.table = []

    def add(self, line):
        self.table.append({
            "index": len(self.table) + 1,
            "definition": line
        })
        return len(self.table)

    def get_definition(self, start_index):
        definition = []
        for i in range(start_index - 1, len(self.table)):
            line = self.table[i]["definition"]
            definition.append(line)
            if line.strip() == "MEND":
                break
        return definition

    def clear(self):
        self.table = []

class ALA:
    def __init__(self):
        self.table = {}

    def set_mapping(self, formal_params, actual_params):
        self.table = {}
        # Pad with empty string if actual params are missing
        for i, f_param in enumerate(formal_params):
            a_param = actual_params[i] if i < len(actual_params) else ""
            self.table[f_param] = a_param

    def get_list(self):
        return [{"formal": f, "actual": a} for f, a in self.table.items()]

    def substitute(self, line):
        # Simple word replacement for formal parameters
        import re
        for f_param, a_param in self.table.items():
            # Replace as whole words only to avoid partial matches
            line = re.sub(rf'\b{re.escape(f_param)}\b', a_param, line)
        return line

    def clear(self):
        self.table = {}
