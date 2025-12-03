import socket
import sys

# QGIS 서버 주소 및 포트
HOST = '127.0.0.1'
PORT = 5003

# 전송할 PyQGIS 코드
code_to_send = """
# 하트 모양 피처를 생성해서 메모리 레이어에 추가
from qgis.core import (
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsField,
    QgsProject
)
from qgis.PyQt.QtCore import QVariant
import math

# 하트의 중심 좌표와 크기
cx, cy = 127.0, 37.0
size = 0.008
num_points = 200

points = []
for i in range(num_points + 1):
    t = math.pi * 2 * i / num_points
    x = size * 16 * math.sin(t) ** 3
    y = -size * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
    points.append(QgsPointXY(cx + x, cy + y))

heart_layer = QgsVectorLayer("Polygon?crs=EPSG:4326", "HeartLayer", "memory")
provider = heart_layer.dataProvider()
provider.addAttributes([QgsField("name", QVariant.String)])
heart_layer.updateFields()

feature = QgsFeature()
feature.setGeometry(QgsGeometry.fromPolygonXY([points]))
feature.setAttributes(["하트1"])
provider.addFeature(feature)
heart_layer.updateExtents()

QgsProject.instance().addMapLayer(heart_layer)
print("✅ 하트 모양 피처 생성 완료")
"""

print("🔌 QGIS 소켓 서버에 연결 시도 중...")

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(30)  # 5초 동안 응답 없으면 예외 발생
        s.connect((HOST, PORT))
        print("✅ 서버 연결 성공")

        print("📤 코드 전송 중...")
        s.sendall(code_to_send.encode('utf-8'))
        print("✅ 코드 전송 완료")

        response = b""
        print("📨 서버 응답 대기 중...")
        while True:
            try:
                data = s.recv(4096)
                if not data:
                    break
                response += data
            except socket.timeout:
                print("⚠️ 응답 타임아웃")
                break

        print("\n📬 QGIS 응답:")
        print(response.decode('utf-8'))

except ConnectionRefusedError:
    print("❌ 서버에 연결할 수 없습니다. QGIS에서 소켓 서버가 실행 중인지 확인하세요.")
    sys.exit(1)

except socket.timeout:
    print("❌ 서버 연결 또는 응답에서 타임아웃이 발생했습니다.")
    sys.exit(1)

except Exception as e:
    print(f"❌ 알 수 없는 에러 발생: {e}")
    sys.exit(1)
