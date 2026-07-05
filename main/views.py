import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import ObHavoSerializer

EXTERNAL_URL = 'https://jsonplaceholder.typicode.com/users'

class UserListAPIView(APIView):
    def get(self, request):
        try:
            resp = requests.get(EXTERNAL_URL, timeout=10)
            resp.raise_for_status()
        except requests.RequestException:
            return Response(
                {'error': "API BILAN BOGLANIB BOLMADI, QAYTA URINIB KO'RING"},
                status=status.HTTP_502_BAD_GATEWAY
            )

        data = resp.json()
        
        result = [
            {
                'id': u['id'],
                'full_name': u['name'],
                'username': u['username'],
                'email': u['email'],
                'city': u['address']['city'],
                'company': u['company']['name'],
            }
            for u in data
        ]
            
        city = request.query_params.get('city')
        if city:
            result = [u for u in result if u['city'].lower() == city.lower()]

        return Response(result, status=status.HTTP_200_OK)


class UserDetailAPIView(APIView):
    def get(self, request, user_id):
        try:
            resp = requests.get(f"{EXTERNAL_URL}/{user_id}", timeout=10)
            if resp.status_code == 404 or resp.json() == {}:
                return Response({'error': 'Foydalanuvchi topilmadi'}, status=status.HTTP_404_NOT_FOUND)
            resp.raise_for_status()
        except requests.RequestException:
            return Response(
                {'error': "Tashqi API bilan bog'lanib bo'lmadi"},
                status=status.HTTP_502_BAD_GATEWAY
            )
            
        u = resp.json()
        clean_data = {
            'id': u['id'],
            'full_name': u['name'],
            'username': u['username'],
            'email': u['email'],
            'city': u['address']['city'],
            'company': u['company']['name'],
        }
        return Response(clean_data, status=status.HTTP_200_OK)


class ObHavoAPIView(APIView):
    def get(self, request):
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')

        if not lat or not lon:
            return Response(
                {'xato': 'lat va lon parametri kerak'},
                status=status.HTTP_400_BAD_REQUEST
            )

        url = 'https://api.open-meteo.com/v1/forecast'
        params = {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
            'timezone': 'auto',
        }

        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
        except requests.RequestException:
            return Response(
                {'xato': 'ob havo API ishlamay qoldi. Keyinroq urinib ko\'ring'},
                status=status.HTTP_502_BAD_GATEWAY
            )
            
        cur = resp.json()['current']

        malumot = {
            'harorat': cur['temperature_2m'],
            'namlik': cur['relative_humidity_2m'],
            'shamol': cur['wind_speed_10m'],
            'vaqt': cur['time'],
        }
        
        serializer = ObHavoSerializer(malumot)
        return Response(serializer.data, status=status.HTTP_200_OK)