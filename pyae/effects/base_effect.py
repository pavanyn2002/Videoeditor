class BaseEffect:
    def __init__(self, name):
        self.name = name
        self.enabled = True
        self.properties = {} # Dict of Property objects

    def apply(self, texture_id, width, height):
        """
        Returns a new texture_id with effect applied.
        Must be implemented by subclasses.
        """
        return texture_id
