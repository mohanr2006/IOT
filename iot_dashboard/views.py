from django.shortcuts import render
from rest_framework import status, views
from rest_framework.response import Response
from .models import Asset, Telemetry, Alert
from .serializers import AssetSerializer, TelemetrySerializer, AlertSerializer
import csv
from django.http import HttpResponse
import numpy as np
from sklearn.linear_model import LinearRegression

class TelemetryCreateView(views.APIView):
    def post(self, request):
        machine_id = request.data.get('machine_id')
        if not machine_id:
            return Response({"error": "machine_id is required"}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            asset = Asset.objects.get(machine_id=machine_id)
        except Asset.DoesNotExist:
            asset = Asset.objects.create(name=f"Machine {machine_id}", machine_id=machine_id)
        
        data = request.data.copy()
        data['asset'] = asset.id
        serializer = TelemetrySerializer(data=data)
        
        if serializer.is_valid():
            telemetry = serializer.save()
            
            # Alerting Logic
            if telemetry.temperature >= 95:
                Alert.objects.get_or_create(
                    asset=asset,
                    severity='High',
                    message=f"Critical Temperature: {telemetry.temperature:.2f} C",
                    resolved=False
                )
            elif telemetry.temperature >= 85:
                 Alert.objects.get_or_create(
                    asset=asset,
                    severity='Low',
                    message=f"Warning Temperature: {telemetry.temperature:.2f} C",
                    resolved=False
                )
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DashboardDataView(views.APIView):
    def get(self, request):
        assets = Asset.objects.all()
        data = []
        for asset in assets:
            latest_telemetry = asset.telemetry.first()
            history = asset.telemetry.all()[:20]
            
            # Simple RUL Prediction (Linear Regression on temperature)
            rul_prediction = "N/A"
            if history.count() >= 5:
                # Need at least a few points to predict
                latest_history = list(reversed(list(history)))
                temps = [t.temperature for t in latest_history]
                X = np.array(range(len(temps))).reshape(-1, 1)
                y = np.array(temps)
                model = LinearRegression().fit(X, y)
                slope = model.coef_[0]
                
                if np.isnan(slope) or np.isinf(slope):
                    rul_prediction = "Error"
                elif slope > 0.01: # Temperature is rising
                    target = 100
                    current_temp = temps[-1]
                    if current_temp >= target:
                        rul_prediction = "0.0m (Critical)"
                    else:
                        remaining_steps = (target - current_temp) / slope
                        # 5 seconds per step
                        seconds = remaining_steps * 5
                        rul_prediction = f"{seconds/60:.1f} min"
                elif slope < -0.01:
                    rul_prediction = "Stable (Cooling)"
                else:
                    rul_prediction = "Stable"

            data.append({
                'id': asset.id,
                'name': asset.name,
                'machine_id': asset.machine_id,
                'latest_temp': float(f"{latest_telemetry.temperature:.1f}") if latest_telemetry else None,
                'latest_vibration': float(f"{latest_telemetry.vibration:.3f}") if latest_telemetry else None,
                'status': 'Healthy' if not asset.alerts.filter(resolved=False, severity='High').exists() else 'Critical',
                'rul': rul_prediction,
                'history': TelemetrySerializer(history, many=True).data
            })
        return Response(data)

class AlertListView(views.APIView):
    def get(self, request):
        alerts = Alert.objects.filter(resolved=False).order_by('-timestamp')
        serializer = AlertSerializer(alerts, many=True)
        return Response(serializer.data)

class ExportCSVView(views.APIView):
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="iot_telemetry_logs.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Timestamp', 'Asset', 'Machine ID', 'Temperature', 'Vibration', 'Pressure'])
        
        telemetry = Telemetry.objects.all().select_related('asset').order_by('-timestamp')
        for t in telemetry:
            writer.writerow([t.timestamp, t.asset.name, t.asset.machine_id, t.temperature, t.vibration, t.pressure])
            
        return response

def dashboard_home(request):
    return render(request, 'dashboard.html')
