import ffmpeg
import numpy as np
import os
from OpenGL.GL import *

class Exporter:
    def __init__(self, render_engine, composition, output_path):
        self.render_engine = render_engine
        self.comp = composition
        self.output_path = output_path

    def render(self):
        """
        Renders the composition and pipes to ffmpeg.
        """
        w, h = self.comp.width, self.comp.height
        fps = self.comp.fps
        duration = self.comp.duration
        total_frames = int(duration * fps)

        # Start ffmpeg process
        process = (
            ffmpeg
            .input('pipe:', format='rawvideo', pix_fmt='rgba', s=f'{w}x{h}', r=fps)
            .output(self.output_path, pix_fmt='yuv420p', vcodec='libx264', r=fps)
            .overwrite_output()
            .run_async(pipe_stdin=True)
        )

        # Create FBO for offscreen rendering
        fbo = glGenFramebuffers(1)
        glBindFramebuffer(GL_FRAMEBUFFER, fbo)

        # Create texture to render to
        tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, None)
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0)

        # Check FBO
        if glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE:
            print("Framebuffer not complete")
            return

        print("Starting Export...")

        for i in range(total_frames):
            t = i / fps

            # Render to FBO
            glBindFramebuffer(GL_FRAMEBUFFER, fbo)
            glViewport(0, 0, w, h)
            self.render_engine.render_frame(t)

            # Read pixels
            pixels = glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE)

            # Pipe to ffmpeg
            process.stdin.write(pixels)

            if i % 10 == 0:
                print(f"Rendered frame {i}/{total_frames}")

        process.stdin.close()
        process.wait()

        # Cleanup
        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        glDeleteFramebuffers(1, [fbo])
        glDeleteTextures(1, [tex])

        print(f"Export finished: {self.output_path}")
