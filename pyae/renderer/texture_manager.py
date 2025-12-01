from OpenGL.GL import *
from pyae.io.importer import Importer

class TextureManager:
    def __init__(self):
        self.textures = {} # path -> texture_id

    def get_texture(self, path):
        if path in self.textures:
            return self.textures[path]

        # Load new
        img = Importer.load_image(path)
        if not img:
            return None

        try:
            texture_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture_id)

            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

            # Convert to bytes
            import numpy as np
            img_data = np.array(list(img.getdata()), np.uint8)

            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
            glBindTexture(GL_TEXTURE_2D, 0)

            self.textures[path] = texture_id
            return texture_id
        except Exception as e:
            print(f"Failed to upload texture {path}: {e}")
            return None
