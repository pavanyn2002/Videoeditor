class Project:
    def __init__(self):
        self.compositions = []
        self.assets = []

    def add_composition(self, comp):
        self.compositions.append(comp)

    def add_asset(self, asset_path):
        self.assets.append(asset_path)
