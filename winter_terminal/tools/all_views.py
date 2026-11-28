import sys, os
sys.path.insert(0, '.')
from make_views import standard, save_views
from cutout import cutout
from PIL import Image, ImageOps
R = '/home/user/truedad-fracture-series/winter_terminal'
std = [('usps', 'USP-S_Polar_Bear'), ('bizon', 'PP-Bizon_Blizzard'), ('deagle', 'Desert_Eagle_Ice_Dragon'),
       ('m4a1s', 'M4A1-S_Gingerbread'), ('mp7', 'MP7_Snowflake'), ('galil', 'Galil_AR_Winter_Forest'),
       ('mp9', 'MP9_Yeti'), ('p250', 'P250_Mulled_Wine'), ('p90', 'P90_Snowman_Bandit'),
       ('glock', 'Glock-18_New_Year_Rush'), ('gloves', 'Sport_Gloves_Reindeer')]
prev = []
for i, name in std:
    O = f'{R}/{name}_ракурсы'; os.makedirs(O, exist_ok=True)
    prev.append(save_views(standard(f'cut/{i}.png'), O, name)); print(name)
# AK-47: user's two 3/4 renders + mirrored
a8 = cutout(Image.open('../images/8.webp')); a9 = cutout(Image.open('../images/9.webp'))
O = f'{R}/AK-47_Polar_Feast_ракурсы'; os.makedirs(O, exist_ok=True)
prev.append(save_views({'1_три_четверти_слева': a8, '2_три_четверти_справа': ImageOps.mirror(a8),
                        '3_крупно_слева': a9, '4_крупно_справа': ImageOps.mirror(a9)}, O, 'AK-47_Polar_Feast')); print('ak')
# AWP: user's side + 3/4 renders
s12 = cutout(Image.open('../images/12.webp')); t13 = cutout(Image.open('../images/13.webp'))
O = f'{R}/AWP_Winter_Herald_ракурсы'; os.makedirs(O, exist_ok=True)
prev.append(save_views({'1_слева': s12, '2_справа': ImageOps.mirror(s12),
                        '3_три_четверти_слева': t13, '4_три_четверти_справа': ImageOps.mirror(t13)}, O, 'AWP_Winter_Herald')); print('awp')
# overview of all previews (small)
cols = 4; tw, th = 680, 376
g = Image.new('RGB', (cols * tw, ((len(prev) + cols - 1) // cols) * th), (40, 40, 40))
for k, sh in enumerate(prev):
    g.paste(sh.resize((tw - 6, th - 6)), ((k % cols) * tw, (k // cols) * th))
g.save('insp/all_views_overview.png')
