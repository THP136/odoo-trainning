import json
import logging
from odoo import http
from odoo.http import request, Response

_logger = logging.getLogger(__name__)


class ContactAPIController(http.Controller):

    @http.route('/api/contacts/create', type='http', auth='none', methods=['POST'], csrf=False, cors='*')
    def create_contact(self):
        """
        Create a new contact via API
        POST /api/contacts/create
        Expected JSON body: {"name": "Contact Name", "email": "email@example.com", "phone": "123456789"}
        """
        try:
            # Parse JSON data from request
            data = json.loads(request.httprequest.data.decode('utf-8'))
            
            # Validate required fields
            if not data.get('name'):
                return self._error_response("Name is required", 400)
            
            # Prepare contact data
            contact_data = {
                'name': data.get('name'),
                'email': data.get('email', False),
                'phone': data.get('phone', False),
                'is_company': data.get('is_company', False),
            }
            
            # Create contact in res.partner model
            contact = request.env['res.partner'].sudo().create(contact_data)
            
            # Prepare response data
            response_data = {
                'success': True,
                'message': 'Contact created successfully',
                'data': {
                    'id': contact.id,
                    'name': contact.name,
                    'email': contact.email or '',
                    'phone': contact.phone or '',
                }
            }
            
            return self._json_response(response_data, 201)
            
        except json.JSONDecodeError:
            return self._error_response("Invalid JSON data", 400)
        except Exception as e:
            _logger.error("Error creating contact: %s", str(e))
            return self._error_response("Internal server error", 500)

    @http.route('/api/contacts/<int:contact_id>', type='http', auth='none', methods=['GET'], csrf=False, cors='*')
    def get_contact(self, contact_id):
        """
        Get contact details by ID
        GET /api/contacts/<int:contact_id>
        """
        try:
            # Search for contact by ID
            contact = request.env['res.partner'].sudo().browse(contact_id)
            
            # Check if contact exists
            if not contact.exists():
                return self._error_response("Contact not found", 404)
            
            # Prepare response data
            response_data = {
                'success': True,
                'data': {
                    'id': contact.id,
                    'name': contact.name,
                    'email': contact.email or '',
                    'phone': contact.phone or '',
                    'company_type': 'company' if contact.is_company else 'person',
                }
            }
            
            return self._json_response(response_data, 200)
            
        except Exception as e:
            _logger.error("Error getting contact: %s", str(e))
            return self._error_response("Internal server error", 500)

    def _json_response(self, data, status_code=200):
        """Helper method to return JSON response"""
        return Response(
            json.dumps(data, ensure_ascii=False, indent=2),
            status=status_code,
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    def _error_response(self, message, status_code=400):
        """Helper method to return error response"""
        error_data = {
            'success': False,
            'error': message
        }
        return self._json_response(error_data, status_code) 