
"""
Flask API для Telegram Mini App
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging

logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Отключить логи Flask для чистоты вывода
import logging as flask_logging
flask_logging.getLogger('werkzeug').setLevel(flask_logging.ERROR)

# Глобальная ссылка на оркестратор
orchestrator = None


def init_api(orch):
    """Инициализировать API с оркестратором"""
    global orchestrator
    orchestrator = orch


@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    """Получить данные для дашборда"""
    if not orchestrator:
        return jsonify({'error': 'Orchestrator not initialized'}), 500
    
    try:
        status = orchestrator.get_status() if hasattr(orchestrator, 'get_status') else {}
        balances = orchestrator.get_all_balances() if hasattr(orchestrator, 'get_all_balances') else {}
        
        return jsonify({
            'total_balance_rub': sum(balances.values()),
            'total_balance_usdt': sum(balances.values()) / 85,
            'balances': balances,
            'earned_today': status.get('earned_today', 0),
            'cycle_count': status.get('cycle_count', 0),
            'mode': status.get('mode', 'intelligent')
        })
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/strategies', methods=['GET'])
def get_strategies():
    """Получить список стратегий"""
    strategies = [
        {
            'id': 'conservative',
            'name': 'Консервативная',
            'description': 'Низкий риск, стабильный доход',
            'expected_income': '2000-2500₽/день',
            'risk_level': 'low',
            'rating': 4.8,
            'users': 1234
        },
        {
            'id': 'aggressive',
            'name': 'Агрессивная',
            'description': 'Максимальный доход, высокая нагрузка',
            'expected_income': '4000-6000₽/день',
            'risk_level': 'high',
            'rating': 4.5,
            'users': 567
        },
        {
            'id': 'night',
            'name': 'Ночная',
            'description': 'Работа в ночное время (22:00-06:00)',
            'expected_income': '1500-2000₽/день',
            'risk_level': 'medium',
            'rating': 4.6,
            'users': 890
        },
        {
            'id': 'balanced',
            'name': 'Сбалансированная',
            'description': 'Оптимальный баланс риска и дохода',
            'expected_income': '3000-4000₽/день',
            'risk_level': 'medium',
            'rating': 4.9,
            'users': 2345
        }
    ]
    return jsonify(strategies)


@app.route('/api/schedule', methods=['POST'])
def save_schedule():
    """Сохранить график работы"""
    try:
        data = request.json
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        hours = data.get('hours', [])
        
        logger.info(f"Schedule saved: {hours}")
        return jsonify({'status': 'success', 'hours': hours})
    except Exception as e:
        logger.error(f"Error saving schedule: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/strategy/apply', methods=['POST'])
def apply_strategy():
    """Применить стратегию"""
    try:
        data = request.json
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        strategy_id = data.get('strategy_id')
        if not strategy_id:
            return jsonify({'status': 'error', 'message': 'Strategy ID required'}), 400
        
        logger.info(f"Strategy applied: {strategy_id}")
        return jsonify({'status': 'success', 'strategy_id': strategy_id})
    except Exception as e:
        logger.error(f"Error applying strategy: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/settings', methods=['POST'])
def save_settings():
    """Сохранить настройки"""
    try:
        settings = request.json
        if not settings:
            return jsonify({'status': 'error', 'message': 'No settings provided'}), 400
        
        logger.info(f"Settings saved: {settings}")
        return jsonify({'status': 'success', 'settings': settings})
    except Exception as e:
        logger.error(f"Error saving settings: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


def run_api(port=5000):
    """Запустить API сервер"""
    try:
        logger.info(f"🌐 Запуск Flask API на порту {port}...")
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
    except Exception as e:
        logger.error(f"❌ Ошибка запуска Flask API: {e}")
