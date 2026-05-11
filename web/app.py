#!/usr/bin/env python3
"""
Web Interface for ArchivesSpace Resource Publisher (experimental)

A local browser-based UI for reviewing and editing collection-level resource
records. Does not replace or modify the command-line tool. Run with:
  python web/app.py
Then open http://127.0.0.1:5002 (or FLASK_PORT from .env) in your browser.
"""

import os
import sys
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

# Load .env from project root
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_project_root, '.env'))
sys.path.insert(0, _project_root)

# Minimal ArchivesSpace client for web only (no dependency on login_materials)
import requests


def _web_client(base_url, username, password):
    """Return a minimal client object that uses session or env credentials only."""
    base_url = (base_url or os.getenv('AS_BASE_URL', '')).rstrip('/')
    username = username or os.getenv('AS_USERNAME', '')
    password = password or os.getenv('AS_PASSWORD', '')
    if not base_url or not username or not password:
        return None

    class _Client:
        def __init__(self):
            self.base_url = base_url
            self.session_token = None

        def login(self):
            url = f"{self.base_url}/users/{username}/login?password={password}"
            try:
                r = requests.post(url, headers={'Content-Type': 'application/json'}, data='', timeout=30)
                if r.status_code >= 300:
                    return (0, r.text)
                self.session_token = r.json().get('session')
                return (1, 'OK') if self.session_token else (0, 'No session in response')
            except Exception as e:
                return (0, str(e))

        def get_object(self, uri):
            if not self.session_token:
                return None
            url = f"{self.base_url}{uri}"
            r = requests.get(url, headers={'X-ArchivesSpace-Session': self.session_token}, timeout=30)
            if r.status_code != 200:
                raise Exception(f"API request failed: {r.status_code} - {r.text}")
            return r.json()

        def update_object(self, uri, data):
            if not self.session_token:
                return False
            url = f"{self.base_url}{uri}"
            r = requests.post(
                url,
                headers={'X-ArchivesSpace-Session': self.session_token, 'Content-Type': 'application/json'},
                json=data,
                timeout=30,
            )
            if r.status_code != 200:
                raise Exception(f"Update failed: {r.status_code} - {r.text}")
            return True

        def create_object(self, uri, data):
            if not self.session_token:
                return None
            url = f"{self.base_url}{uri}"
            r = requests.post(
                url,
                headers={'X-ArchivesSpace-Session': self.session_token, 'Content-Type': 'application/json'},
                json=data,
                timeout=30,
            )
            if r.status_code != 200:
                raise Exception(f"Create failed: {r.status_code} - {r.text}")
            return r.json()

    return _Client()


app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-change-in-production')


def _get_client():
    base_url = session.get('client_base_url') or os.getenv('AS_BASE_URL')
    username = session.get('client_username') or os.getenv('AS_USERNAME')
    password = session.get('client_password') or os.getenv('AS_PASSWORD')
    return _web_client(base_url, username, password)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/login', methods=['POST'])
def api_login():
    try:
        data = request.json or {}
        base_url = (data.get('base_url') or os.getenv('AS_BASE_URL', '')).strip().rstrip('/')
        username = (data.get('username') or os.getenv('AS_USERNAME', '')).strip()
        password = data.get('password') or os.getenv('AS_PASSWORD', '')

        if not base_url or not username or not password:
            return jsonify({
                'success': False,
                'error': 'Missing credentials. Provide base URL, username, and password (or set AS_BASE_URL, AS_USERNAME, AS_PASSWORD in .env).',
            }), 400

        client = _web_client(base_url, username, password)
        if not client:
            return jsonify({'success': False, 'error': 'Could not create client'}), 400

        code, msg = client.login()
        if code != 1:
            return jsonify({'success': False, 'error': msg or 'Login failed'}), 401

        session['client_base_url'] = base_url
        session['client_username'] = username
        session['client_password'] = password
        return jsonify({'success': True, 'message': 'Login successful'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/resource/<resource_id>', methods=['GET'])
def api_get_resource(resource_id):
    repository_id = request.args.get('repository_id', '2')
    try:
        client = _get_client()
        if not client:
            return jsonify({'success': False, 'error': 'Not authenticated. Please log in first.'}), 401
        code, msg = client.login()
        if code != 1:
            return jsonify({'success': False, 'error': 'Authentication failed'}), 401

        uri = f"/repositories/{repository_id}/resources/{resource_id}"
        record = client.get_object(uri)
        return jsonify({'success': True, 'record': record})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/resource/<resource_id>/save', methods=['POST'])
def api_save_resource(resource_id):
    try:
        data = request.json
        if not data or 'record' not in data:
            return jsonify({'success': False, 'error': 'Request body must include "record"'}), 400

        record = data['record']
        uri = record.get('uri')
        if not uri:
            return jsonify({'success': False, 'error': 'Record has no URI'}), 400

        client = _get_client()
        if not client:
            return jsonify({'success': False, 'error': 'Not authenticated. Please log in first.'}), 401
        code, msg = client.login()
        if code != 1:
            return jsonify({'success': False, 'error': 'Authentication failed'}), 401

        payload = record.copy()
        for key in ('uri', 'created_by', 'last_modified_by', 'create_time', 'system_mtime', 'user_mtime'):
            payload.pop(key, None)

        success = client.update_object(uri, payload)
        if success:
            return jsonify({'success': True, 'message': 'Changes saved successfully'})
        return jsonify({'success': False, 'error': 'Save failed'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def _check_external_publish_config():
    """Return (ok: bool, message: str)."""
    required = ['AS_PUB_AUTH_URL', 'AS_PUB_ARCHIVES_WEST_URL', 'AS_PUB_MARC_URL']
    missing = [v for v in required if not os.getenv(v)]
    if missing:
        return False, f"Missing .env: {', '.join(missing)}"
    return True, "Configured"


def _create_publish_event(client, resource_id, event_type, agent_role):
    """Create an ArchivesSpace event (EAD published/revised or MARC published/revised)."""
    import json
    from datetime import datetime
    try:
        record = client.get_object(f"/repositories/2/resources/{resource_id}")
        resource_uri = record.get('uri')
        if not resource_uri:
            return False
        event_path = os.path.join(_project_root, 'event.json')
        if not os.path.exists(event_path):
            return False
        with open(event_path, 'r') as f:
            event_data = json.load(f)
        event_data['event_type'] = event_type
        event_data['linked_agents'][0]['role'] = agent_role
        event_data['linked_records'][0]['ref'] = resource_uri
        event_data['date']['begin'] = datetime.today().strftime('%Y-%m-%d')
        for key in list(event_data.get('date', {}).keys()):
            if key not in ('begin', 'date_type', 'label', 'jsonmodel_type'):
                event_data['date'].pop(key, None)
        client.create_object('/repositories/2/events', event_data)
        return True
    except Exception:
        return False


def _create_ark_url(ark_value):
    if not ark_value or not str(ark_value).strip():
        return None
    return f"http://archiveswest.orbiscascade.org/findaid/ark:/{ark_value.strip()}"


@app.route('/api/arks/status', methods=['GET'])
def api_arks_status():
    """Return number of ARKs available in data/arks.csv"""
    try:
        from utils.ark_manager import create_ark_manager
        ark_file = os.path.join(_project_root, 'data', 'arks.csv')
        manager = create_ark_manager(ark_file)
        count = manager.get_ark_count()
        return jsonify({'success': True, 'available': count, 'file_exists': os.path.exists(ark_file)})
    except Exception as e:
        return jsonify({'success': True, 'available': 0, 'file_exists': False, 'error': str(e)})


@app.route('/api/arks/next', methods=['POST'])
def api_arks_next():
    """Get the next ARK from data/arks.csv, remove it from the file, return ark_id and ead_location URL."""
    try:
        from utils.ark_manager import create_ark_manager
        ark_file = os.path.join(_project_root, 'data', 'arks.csv')
        manager = create_ark_manager(ark_file)
        ark_id = manager.get_next_ark()
        if not ark_id:
            return jsonify({'success': False, 'error': 'No ARKs available or file not found.'}), 400
        manager.remove_ark(ark_id)
        url = _create_ark_url(ark_id)
        return jsonify({'success': True, 'ark_id': ark_id, 'ead_location': url})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/external-publish/status', methods=['GET'])
def api_external_publish_status():
    ok, message = _check_external_publish_config()
    return jsonify({'success': True, 'configured': ok, 'message': message})


@app.route('/api/resource/<resource_id>/publish-archives-west', methods=['POST'])
def api_publish_archives_west(resource_id):
    try:
        ok, _ = _check_external_publish_config()
        if not ok:
            return jsonify({'success': False, 'error': 'External publishing not configured. Set AS_PUB_* in .env.'}), 400
        username = session.get('client_username') or os.getenv('AS_USERNAME')
        password = session.get('client_password') or os.getenv('AS_PASSWORD')
        if not username or not password:
            return jsonify({'success': False, 'error': 'Not authenticated.'}), 401
        from core.external_publisher import ExternalPublisher
        pub = ExternalPublisher()
        if not pub.authenticate(username, password):
            pub.close_session()
            return jsonify({'success': False, 'error': 'External publishing authentication failed.'}), 401
        success = pub.publish_to_archives_west(resource_id)
        pub.close_session()
        if not success:
            return jsonify({'success': False, 'error': 'Archives West publish failed.'}), 500
        client = _get_client()
        if client and client.login()[0] == 1:
            try:
                record = client.get_object(f"/repositories/2/resources/{resource_id}")
                linked = record.get("linked_events", [])
                has_ead = False
                for ref in linked:
                    ev = client.get_object(ref["ref"])
                    if ev and ev.get("event_type") in ("EAD published", "EAD revised"):
                        has_ead = True
                        break
                event_type = "EAD published" if not has_ead else "EAD revised"
                _create_publish_event(client, resource_id, event_type, "uploaded_by")
            except Exception:
                pass
        return jsonify({'success': True, 'message': 'Published to Archives West.'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/resource/<resource_id>/publish-marc', methods=['POST'])
def api_publish_marc(resource_id):
    try:
        ok, _ = _check_external_publish_config()
        if not ok:
            return jsonify({'success': False, 'error': 'External publishing not configured. Set AS_PUB_* in .env.'}), 400
        username = session.get('client_username') or os.getenv('AS_USERNAME')
        password = session.get('client_password') or os.getenv('AS_PASSWORD')
        if not username or not password:
            return jsonify({'success': False, 'error': 'Not authenticated.'}), 401
        from core.external_publisher import ExternalPublisher
        pub = ExternalPublisher()
        if not pub.authenticate(username, password):
            pub.close_session()
            return jsonify({'success': False, 'error': 'MARC authentication failed.'}), 401
        success = pub.publish_marc_record(resource_id)
        pub.close_session()
        if not success:
            return jsonify({'success': False, 'error': 'MARC publish failed.'}), 500
        client = _get_client()
        if client and client.login()[0] == 1:
            try:
                record = client.get_object(f"/repositories/2/resources/{resource_id}")
                ud = record.get("user_defined") or {}
                string_1 = (ud.get("string_1") or "").strip()
                has_number_in_string1 = len(string_1) > 0 and any(c.isdigit() for c in string_1)
                if has_number_in_string1:
                    event_type = "MARC revised"
                else:
                    linked = record.get("linked_events", [])
                    has_marc = False
                    for ref in linked:
                        ev = client.get_object(ref["ref"])
                        if ev and ev.get("event_type") in ("MARC published", "MARC revised"):
                            has_marc = True
                            break
                    event_type = "MARC revised" if has_marc else "MARC published"
                _create_publish_event(client, resource_id, event_type, "cataloger")
            except Exception:
                pass
        return jsonify({'success': True, 'message': 'MARC record created/updated.'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def _inventory_sync_available():
    try:
        from processors.inventory_sync_processor import check_inventory_sync_available, validate_alma_config
        if not check_inventory_sync_available():
            return False, "Inventory sync modules not available"
        ok, msg = validate_alma_config()
        return ok, msg
    except Exception as e:
        return False, str(e)


@app.route('/api/inventory-sync/status', methods=['GET'])
def api_inventory_sync_status():
    ok, message = _inventory_sync_available()
    return jsonify({'success': True, 'available': ok, 'message': message})


@app.route('/api/resource/<resource_id>/inventory-sync', methods=['POST'])
def api_inventory_sync(resource_id):
    try:
        data = request.json or {}
        run_sequence = data.get('run_sequence', False)
        from processors.inventory_sync_processor import (
            check_inventory_sync_available,
            validate_alma_config,
            run_inventory_tool,
            run_inventory_sequence,
        )
        if not check_inventory_sync_available():
            return jsonify({'success': False, 'error': 'Inventory sync not available.'}), 400
        ok, msg = validate_alma_config()
        if not ok:
            return jsonify({'success': False, 'error': msg}), 400
        if run_sequence:
            success = run_inventory_sequence(resource_id)
        else:
            tool_number = data.get('tool_number', 1)
            success = run_inventory_tool(tool_number, resource_id)
        if success:
            return jsonify({'success': True, 'message': 'Inventory sync completed.'})
        return jsonify({'success': False, 'error': 'Inventory sync failed.'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', '5002'))
    debug = os.getenv('FLASK_DEBUG', 'false').lower() in ('1', 'true', 'yes')
    print(f"ArchivesSpace Resource Publisher (web) - experimental")
    print(f"Open http://127.0.0.1:{port} in your browser.")
    app.run(host='127.0.0.1', port=port, debug=debug)
