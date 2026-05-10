import cv2
import numpy as np
import matplotlib.pyplot as plt
import json


# Cargar imagen aérea del campo

field_img = cv2.imread("field_example.jpg") 
field_img = cv2.cvtColor(field_img, cv2.COLOR_BGR2RGB)
h, w, _ = field_img.shape

heatmap = np.zeros((h, w), dtype=np.float32)


# Definir posiciones Y de las 10 filas 
y_positions = [
    int(h*0.05),  # fila 1
    int(h*0.15),  # fila 2
    int(h*0.25),  # fila 3
    int(h*0.35),  # fila 4
    int(h*0.45),  # fila 5
    int(h*0.55),  # fila 6
    int(h*0.65),  # fila 7
    int(h*0.75),  # fila 8
    int(h*0.85),  # fila 9
    int(h*0.95)   # fila 10
]

# Cargar JSON de regiones
with open("navigation_map_log.json", "r") as f:
    lines = f.readlines()

regions = [json.loads(line) for line in lines]


# Mapear QRs a posiciones de heatmap
num_qr_per_row = 6
qr_size = 20 
x_positions = np.linspace(qr_size, w - qr_size, num_qr_per_row)

# Agregar densidad según las regiones
for region in regions:
    from_qr = region["from"]  # [X,Y]
    to_qr = region["to"]      # [X,Y]
    weeds = region["weeds"]   # lista de detecciones

    weed_count = len(weeds)
    if weed_count == 0:
        continue

    from_row = int(from_qr[1]) - 1
    to_row = int(to_qr[1]) - 1
    from_col = int(from_qr[0]) - 1
    to_col = int(to_qr[0]) - 1

    for r in range(min(from_row, to_row), max(from_row, to_row)+1):
        if r >= len(y_positions):
            continue
        y_row = y_positions[r]

        x_start = int(x_positions[min(from_col, to_col)])
        x_end = int(x_positions[max(from_col, to_col)])

        # Sumar la densidad a todo el tramo entre QR from hasta to
        heatmap[y_row-qr_size:y_row+qr_size, x_start:x_end+qr_size] += weed_count


# Suavizar heatmap

heatmap = cv2.GaussianBlur(heatmap, (101, 101), 0)


# Superponer sobre imagen aérea

plt.figure(figsize=(12, 8))
plt.imshow(field_img)
plt.imshow(heatmap, cmap='jet', alpha=0.5)
plt.colorbar(label="Densidad de maleza")


for row_idx, y_row in enumerate(y_positions):
    for i, x in enumerate(x_positions):
        rect = plt.Rectangle((x-qr_size/2, y_row-qr_size/2), qr_size, qr_size,
                             color='black')
        plt.gca().add_patch(rect)
        qr_number = 11 + row_idx*10 + i
        plt.text(x, y_row-qr_size, str(qr_number), color='white',
                 ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.title("Mapa de calor de maleza con QRs y numeración")
plt.axis('off')
plt.show()

