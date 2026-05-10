# ROBOT MÓVIL AUTÓNOMO PARA LA MONITORIZACIÓN INTELIGENTE DE CULTIVOS  (ros2_ws)

<p align="center">
  <img src="resource/banner_robot.png" alt="Agricultural Robot Banner" width="300">
</p>

## Vehículo Terrestre Autónomo de Bajo Coste para Monitorización Hortícola

[Report Bug](https://github.com/williansatay-dev/ros2_ws/issues)

## Introducción

Este repositorio forma parte del Trabajo de Fin de Grado (TFG) presenta el diseño y desarrollo de un **vehículo terrestre autónomo de bajo coste** orientado a la monitorización de cultivos hortícolas, específicamente para la supervisión de lechugas. 

El objetivo central es proporcionar una herramienta de agricultura de precisión accesible a pequeñas explotaciones. El sistema ha sido validado mediante pruebas físicas en la zona del **Baix Llobregat (España)** y simulaciones.

### Características Principales:
- **Hardware:** Basado en Raspberry Pi 5.
- **Software:
** Operando bajo **ROS 2 Jazzy**.
**  **
- **IA y Visión:** Detección mediante modelo **YOLOv8n** entrenado para identificar el cultivo y diversas clases de malezas.
- **Navegación:** Técnicas de visión por computador validadas previamente en **Gazebo Harmonic**.


## Notas

- **Simulación:** Se recomienda el uso de Gazebo Harmonic.
- **Configuración:** Asegúrese de que el entorno de ROS 2 Jazzy esté correctamente instalado y las dependencias de Python (Ultralytics, OpenCV) sean las adecuadas.
- **Motor test:** Hay un código dentro del nodo controlador de motores que sirve para testear en campo la respuesta de los motores.
- **best.pt:** De usarse el nodo lanzador general se ha de colocar el modelo "best.pt" en la carpeta en la cual se instala el "ai_right_node.py" al realizar el colcon build. De realizarse el lanzamiento uno a uno de los nodos se ha de colocar el best.pt en la misma carpeta que tiene el nodo "ai_right_node.py" dentro de la carpeta src.
- **Heatmap:** Para la generación del heatmap, se ha de colocar el "navigation_map_log.json" conseguido en la sesión de navegación y ejecutar el archivo "Codigo generador del Heatmap.py"
 
## Licencia
El código tiene licencia Apache 2.0.

## Referencia

Para la simulación del robot se utilizó el modelo de acelgas desarrollado por: 

MARTINI, M.; AMBROSIO, M.; NAVONE, A.; TUBERGA, B. y CHIABERGE, M. Enhancing visual autonomous navigation in row-based crops with effective synthetic data generation. Precision Agriculture [en línea]. 2024, vol. 25, n.º 6, p. 2881-2902. [Consulta: 17/01/2026]. Disponible en: https://doi.org/10.1007/s11119-024-10157-6

El link al repositorio de GitHub es: 
https://github.com/PIC4SeR/AutomaticRowCropGenerator
