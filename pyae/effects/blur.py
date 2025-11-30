from pyae.effects.base_effect import BaseEffect
from pyae.renderer.gl_utils import compile_shader, create_quad_vao
from OpenGL.GL import *
import numpy as np

# Gaussian Blur Shader (Simplified 9-tap)
FS_BLUR = """
#version 330
in vec2 TexCoord;
out vec4 FragColor;

uniform sampler2D uTexture;
uniform bool uHorizontal;
uniform float uWeight[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
uniform float uScale; // 1.0 / resolution

void main() {
    vec2 tex_offset = vec2(1.0, 1.0) * uScale;
    if (uHorizontal) {
        tex_offset.y = 0.0;
    } else {
        tex_offset.x = 0.0;
    }

    vec3 result = texture(uTexture, TexCoord).rgb * uWeight[0];
    for(int i = 1; i < 5; ++i) {
        result += texture(uTexture, TexCoord + vec2(tex_offset.x * i, tex_offset.y * i)).rgb * uWeight[i];
        result += texture(uTexture, TexCoord - vec2(tex_offset.x * i, tex_offset.y * i)).rgb * uWeight[i];
    }
    FragColor = vec4(result, 1.0);
}
"""

# We need a Vertex Shader for full screen quad (reuse the renderer one or make new)
VS_BLUR = """
#version 330
layout(location = 0) in vec2 aPos;
layout(location = 1) in vec2 aTexCoord;
out vec2 TexCoord;
void main() {
    gl_Position = vec4(aPos, 0.0, 1.0);
    TexCoord = aTexCoord;
}
"""

class BlurEffect(BaseEffect):
    def __init__(self):
        super().__init__("Gaussian Blur")
        self.shader = None
        self.vao = None
        self.fbo = None
        self.pingpong_tex = [] # 2 textures
        self.initialized = False

    def init_gl(self, width, height):
        if self.initialized: return
        self.shader = compile_shader(VS_BLUR, FS_BLUR)
        self.vao, _ = create_quad_vao()

        # Create FBOs and Textures for ping-pong
        self.fbo = glGenFramebuffers(1)
        glBindFramebuffer(GL_FRAMEBUFFER, self.fbo)

        for i in range(2):
            tex = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, tex)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, None)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            self.pingpong_tex.append(tex)

        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        self.initialized = True
        self.width = width
        self.height = height

    def apply(self, texture_id, width, height):
        if not self.initialized:
            self.init_gl(width, height)

        glUseProgram(self.shader)
        glBindVertexArray(self.vao)

        horizontal = True
        amount = 4 # passes
        first_iteration = True

        for i in range(amount):
            glBindFramebuffer(GL_FRAMEBUFFER, self.fbo)
            glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D,
                                   self.pingpong_tex[1 if horizontal else 0], 0)

            glUniform1i(glGetUniformLocation(self.shader, "uHorizontal"), 1 if horizontal else 0)
            glUniform1f(glGetUniformLocation(self.shader, "uScale"), 1.0 / (width if horizontal else height))

            # Input texture
            glActiveTexture(GL_TEXTURE0)
            if first_iteration:
                glBindTexture(GL_TEXTURE_2D, texture_id)
            else:
                glBindTexture(GL_TEXTURE_2D, self.pingpong_tex[0 if horizontal else 1])

            glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, None)

            horizontal = not horizontal
            if first_iteration: first_iteration = False

        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        return self.pingpong_tex[0 if horizontal else 1] # Return the last written texture
