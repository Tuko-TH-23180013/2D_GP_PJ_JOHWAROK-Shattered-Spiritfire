import unittest
from unittest.mock import Mock,patch
from Ui.HUD.text_cache import TextCache

class TextCacheTests(unittest.TestCase):
    def test_reuse_font_identity_and_bounded_eviction(self):
        cache=TextCache(2)
        font=Mock()
        with patch('Ui.HUD.text_cache.p2d.renderer',Mock(),create=True), \
             patch('Ui.HUD.text_cache.TTF_RenderUTF8_Blended',return_value=Mock()) as render, \
             patch('Ui.HUD.text_cache.sdl2.SDL_CreateTextureFromSurface',return_value=Mock()), \
             patch('Ui.HUD.text_cache.sdl2.SDL_FreeSurface') as free, \
             patch('Ui.HUD.text_cache.sdl2.SDL_SetTextureScaleMode'), \
             patch('Ui.HUD.text_cache.p2d.Image',side_effect=lambda t:Mock()):
            first=cache.get(font,'one')
            self.assertIs(cache.get(font,'one'),first)
            cache.get(font,'two')
            cache.get(font,'one')
            cache.get(font,'three')
            self.assertEqual(len(cache.images),2)
            self.assertIs(cache.get(font,'one'),first)
            cache.get(font,'two')
            self.assertEqual(render.call_count,4)
            self.assertEqual(free.call_count,4)
