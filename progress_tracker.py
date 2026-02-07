#!/usr/bin/env python3
"""
LOOKSMAX Progress Tracker
Seguimiento de métricas y progreso estético
"""

import json
import datetime
import os
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import matplotlib.pyplot as plt
import numpy as np

@dataclass
class DailyMetrics:
    """Métricas diarias de seguimiento"""
    date: str
    weight: float  # kg
    sleep_hours: float
    water_intake: float  # litros
    skin_rating: int  # 1-10
    energy_level: int  # 1-10
    mood: int  # 1-10
    workout_done: bool
    skincare_done: bool
    notes: str = ""

@dataclass
class WeeklyMetrics:
    """Métricas semanales"""
    week_start: str
    avg_weight: float
    body_measurements: Dict[str, float]  # pecho, cintura, etc.
    workout_count: int
    progress_photos: List[str]  # rutas a fotos
    achievements: List[str]
    challenges: List[str]

class LooksmaxTracker:
    """Sistema de seguimiento LOOKSMAX"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.daily_file = os.path.join(data_dir, "daily_metrics.json")
        self.weekly_file = os.path.join(data_dir, "weekly_metrics.json")
        self.photos_dir = os.path.join(data_dir, "progress_photos")
        
        # Crear directorios si no existen
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(self.photos_dir, exist_ok=True)
        
        # Cargar datos existentes
        self.daily_data = self._load_json(self.daily_file, [])
        self.weekly_data = self._load_json(self.weekly_file, [])
    
    def _load_json(self, filepath: str, default):
        """Cargar datos JSON"""
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default
    
    def _save_json(self, filepath: str, data):
        """Guardar datos JSON"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add_daily_entry(self, metrics: DailyMetrics):
        """Añadir entrada diaria"""
        self.daily_data.append(asdict(metrics))
        self._save_json(self.daily_file, self.daily_data)
        print(f"✅ Entrada diaria guardada para {metrics.date}")
    
    def add_weekly_entry(self, metrics: WeeklyMetrics):
        """Añadir entrada semanal"""
        self.weekly_data.append(asdict(metrics))
        self._save_json(self.weekly_file, self.weekly_data)
        print(f"✅ Entrada semanal guardada para semana {metrics.week_start}")
    
    def get_current_week_metrics(self) -> Optional[Dict]:
        """Obtener métricas de la semana actual"""
        today = datetime.date.today()
        current_week = today.isocalendar()[1]
        
        for week_data in self.weekly_data:
            week_date = datetime.datetime.strptime(week_data['week_start'], '%Y-%m-%d').date()
            if week_date.isocalendar()[1] == current_week:
                return week_data
        return None
    
    def generate_weight_graph(self, output_path: str = "weight_progress.png"):
        """Generar gráfico de progreso de peso"""
        if not self.daily_data:
            print("❌ No hay datos diarios")
            return
        
        dates = []
        weights = []
        
        for entry in self.daily_data[-30:]:  # Últimos 30 días
            dates.append(entry['date'])
            weights.append(entry['weight'])
        
        plt.figure(figsize=(12, 6))
        plt.plot(dates, weights, 'b-o', linewidth=2, markersize=6)
        plt.title('Progreso de Peso - Últimos 30 días', fontsize=16, fontweight='bold')
        plt.xlabel('Fecha', fontsize=12)
        plt.ylabel('Peso (kg)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Añadir línea de tendencia
        if len(weights) > 1:
            x_numeric = np.arange(len(weights))
            z = np.polyfit(x_numeric, weights, 1)
            p = np.poly1d(z)
            plt.plot(dates, p(x_numeric), "r--", alpha=0.5, label=f'Tendencia: {z[0]:.2f} kg/día')
            plt.legend()
        
        plt.savefig(output_path, dpi=300)
        print(f"📊 Gráfico guardado: {output_path}")
        plt.close()
    
    def generate_skin_rating_graph(self, output_path: str = "skin_progress.png"):
        """Generar gráfico de calidad de piel"""
        if not self.daily_data:
            print("❌ No hay datos diarios")
            return
        
        dates = []
        skin_ratings = []
        
        for entry in self.daily_data[-30:]:
            dates.append(entry['date'])
            skin_ratings.append(entry['skin_rating'])
        
        plt.figure(figsize=(12, 6))
        plt.plot(dates, skin_ratings, 'g-s', linewidth=2, markersize=6)
        plt.title('Calidad de Piel - Últimos 30 días', fontsize=16, fontweight='bold')
        plt.xlabel('Fecha', fontsize=12)
        plt.ylabel('Rating (1-10)', fontsize=12)
        plt.ylim(0, 11)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        plt.savefig(output_path, dpi=300)
        print(f"📊 Gráfico guardado: {output_path}")
        plt.close()
    
    def generate_weekly_report(self) -> str:
        """Generar reporte semanal"""
        current_week = self.get_current_week_metrics()
        
        if not current_week:
            return "❌ No hay datos de la semana actual"
        
        report = f"""
📊 REPORTE SEMANAL LOOKSMAX
===========================
Semana: {current_week['week_start']}

📈 MÉTRICAS:
• Peso promedio: {current_week['avg_weight']:.1f} kg
• Entrenamientos: {current_week['workout_count']}/7 días

📏 MEDIDAS CORPORALES:
"""
        for body_part, measurement in current_week['body_measurements'].items():
            report += f"  • {body_part.capitalize()}: {measurement:.1f} cm\n"
        
        report += f"""
🏆 LOGROS:
"""
        for achievement in current_week['achievements']:
            report += f"  ✓ {achievement}\n"
        
        report += f"""
🎯 DESAFÍOS:
"""
        for challenge in current_week['challenges']:
            report += f"  • {challenge}\n"
        
        report += f"""
📸 FOTOS DE PROGRESO: {len(current_week['progress_photos'])} esta semana
"""
        return report
    
    def interactive_daily_entry(self):
        """Entrada interactiva diaria"""
        print("\n📝 ENTRADA DIARIA LOOKSMAX")
        print("=" * 30)
        
        today = datetime.date.today().isoformat()
        print(f"Fecha: {today}")
        
        try:
            weight = float(input("Peso (kg): "))
            sleep_hours = float(input("Horas de sueño: "))
            water_intake = float(input("Agua consumida (L): "))
            skin_rating = int(input("Calidad de piel (1-10): "))
            energy_level = int(input("Nivel de energía (1-10): "))
            mood = int(input("Estado de ánimo (1-10): "))
            workout_done = input("¿Entrenamiento hecho? (s/n): ").lower() == 's'
            skincare_done = input("¿Skincare completo? (s/n): ").lower() == 's'
            notes = input("Notas adicionales: ")
            
            metrics = DailyMetrics(
                date=today,
                weight=weight,
                sleep_hours=sleep_hours,
                water_intake=water_intake,
                skin_rating=skin_rating,
                energy_level=energy_level,
                mood=mood,
                workout_done=workout_done,
                skincare_done=skincare_done,
                notes=notes
            )
            
            self.add_daily_entry(metrics)
            
        except ValueError as e:
            print(f"❌ Error en los datos: {e}")

def main():
    """Función principal"""
    tracker = LooksmaxTracker()
    
    while True:
        print("\n🎯 LOOKSMAX TRACKER")
        print("=" * 30)
        print("1. 📝 Entrada diaria")
        print("2. 📊 Ver reporte semanal")
        print("3. 📈 Generar gráficos")
        print("4. 💾 Guardar datos")
        print("5. 🚪 Salir")
        
        choice = input("\nSelecciona opción (1-5): ")
        
        if choice == "1":
            tracker.interactive_daily_entry()
        
        elif choice == "2":
            report = tracker.generate_weekly_report()
            print(report)
        
        elif choice == "3":
            print("\n📊 Generando gráficos...")
            tracker.generate_weight_graph()
            tracker.generate_skin_rating_graph()
            print("✅ Gráficos generados en el directorio actual")
        
        elif choice == "4":
            # Los datos se guardan automáticamente
            print("✅ Datos guardados automáticamente")
        
        elif choice == "5":
            print("👋 ¡Hasta luego!")
            break
        
        else:
            print("❌ Opción no válida")

if __name__ == "__main__":
    main()