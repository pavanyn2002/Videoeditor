from OpenGL.GL import *
import numpy as np
from pyae.renderer.gl_utils import compile_shader, create_quad_vao

# Basic Quad Shader
VS_SOURCE = """
#version 330
layout(location = 0) in vec2 aPos;
layout(location = 1) in vec2 aTexCoord;

uniform mat4 uModel;
uniform mat4 uProjection;

out vec2 TexCoord;

void main() {
    gl_Position = uProjection * uModel * vec4(aPos, 0.0, 1.0);
    TexCoord = aTexCoord;
}
"""

FS_SOURCE = """
#version 330
in vec2 TexCoord;
out vec4 FragColor;

uniform sampler2D uTexture;
uniform vec4 uColor;
uniform int uUseTexture;

void main() {
    if (uUseTexture == 1) {
        vec4 texColor = texture(uTexture, TexCoord);
        FragColor = texColor * uColor;
    } else {
        FragColor = uColor;
    }
}
"""

class Renderer:
    def __init__(self):
        self.shader = None
        self.quad_vao = None
        self.quad_count = 0
        self.initialized = False

    def init_gl(self):
        if self.initialized: return
        self.shader = compile_shader(VS_SOURCE, FS_SOURCE)
        self.quad_vao, self.quad_count = create_quad_vao()

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        self.initialized = True

    def clear(self, r, g, b, a):
        glClearColor(r, g, b, a)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    def draw_layer(self, texture_id, model_matrix, proj_matrix, color=(1,1,1,1), use_texture=True):
        if not self.initialized: return

        glUseProgram(self.shader)

        # Set uniforms
        glUniformMatrix4fv(glGetUniformLocation(self.shader, "uModel"), 1, GL_FALSE, model_matrix)
        glUniformMatrix4fv(glGetUniformLocation(self.shader, "uProjection"), 1, GL_FALSE, proj_matrix)
        glUniform4f(glGetUniformLocation(self.shader, "uColor"), *color)
        glUniform1i(glGetUniformLocation(self.shader, "uUseTexture"), 1 if use_texture else 0)

        if use_texture and texture_id:
            glActiveTexture(GL_TEXTURE0)
            glBindTexture(GL_TEXTURE_2D, texture_id)
            glUniform1i(glGetUniformLocation(self.shader, "uTexture"), 0)

        glBindVertexArray(self.quad_vao)
        glDrawElements(GL_TRIANGLES, self.quad_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
