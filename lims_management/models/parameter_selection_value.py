# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LimsParameterSelectionValue(models.Model):
    _name = 'lims.parameter.selection.value'
    _description = 'Valores de Selección de Parámetros con Configuración'
    _order = 'parameter_id, sequence, id'
    _rec_name = 'value'

    parameter_id = fields.Many2one(
        'lims.analysis.parameter',
        string='Parámetro',
        required=True,
        ondelete='cascade',
        domain=[('value_type', '=', 'selection')]
    )
    
    value = fields.Char(
        string='Valor',
        required=True,
        help='Valor de la opción (ej: Positivo, Negativo, Reactivo)'
    )
    
    is_normal = fields.Boolean(
        string='Es Normal',
        default=True,
        help='Marcar si este valor se considera dentro del rango normal'
    )
    
    is_critical = fields.Boolean(
        string='Es Crítico',
        default=False,
        help='Marcar si este valor requiere atención inmediata'
    )
    
    sequence = fields.Integer(
        string='Secuencia',
        default=10,
        help='Orden de aparición en las listas'
    )
    
    notes_template = fields.Text(
        string='Plantilla de Notas',
        help='Texto que se agregará automáticamente a las notas cuando se seleccione este valor crítico'
    )
    
    active = fields.Boolean(
        string='Activo',
        default=True
    )
    
    # Campo computado para mostrar el estado
    status_display = fields.Char(
        string='Estado',
        compute='_compute_status_display'
    )
    
    @api.depends('is_normal', 'is_critical')
    def _compute_status_display(self):
        """Calcula el texto de estado para mostrar."""
        for record in self:
            if record.is_critical:
                record.status_display = 'Crítico'
            elif not record.is_normal:
                record.status_display = 'Anormal'
            else:
                record.status_display = 'Normal'
    
    @api.constrains('is_normal', 'is_critical')
    def _check_status_consistency(self):
        """Verifica que un valor crítico no sea marcado como normal."""
        for record in self:
            if record.is_critical and record.is_normal:
                raise ValidationError('Un valor no puede ser crítico y normal al mismo tiempo.')
    
    @api.constrains('value', 'parameter_id')
    def _check_value_unique(self):
        """Verifica que no haya valores duplicados para el mismo parámetro."""
        for record in self:
            domain = [
                ('parameter_id', '=', record.parameter_id.id),
                ('value', '=ilike', record.value),
                ('id', '!=', record.id)
            ]
            if self.search_count(domain) > 0:
                raise ValidationError(
                    f'El valor "{record.value}" ya existe para el parámetro {record.parameter_id.name}.'
                )
    
    def name_get(self):
        """Personaliza la visualización del nombre."""
        result = []
        for record in self:
            name = f"{record.value} ({record.status_display})"
            result.append((record.id, name))
        return result