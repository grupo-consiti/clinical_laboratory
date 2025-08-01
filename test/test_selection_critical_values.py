#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para probar la funcionalidad de valores críticos en parámetros de selección.
Crea órdenes de laboratorio con análisis que incluyen parámetros de selección
y genera resultados con valores críticos.
"""

import odoo
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


def create_test_orders_with_selection_params(cr):
    """Crea órdenes de laboratorio con parámetros de tipo selección."""
    env = odoo.api.Environment(cr, odoo.SUPERUSER_ID, {})
    
    # Obtener pacientes demo
    patients = [
        env.ref('lims_management.demo_patient_1'),  # Benigno Gándara (masculino, 45)
        env.ref('lims_management.demo_patient_2'),  # María López (femenino, 28)
        env.ref('lims_management.demo_patient_3'),  # Pedro Jiménez (masculino, 62)
    ]
    
    # Crear análisis con parámetros de selección
    analysis_data = [
        {
            'name': 'Panel de Enfermedades Infecciosas',
            'code': 'PANEL-INF',
            'parameters': [
                env.ref('lims_management.param_hiv'),
                env.ref('lims_management.param_hbsag'),
                env.ref('lims_management.param_vdrl'),
            ]
        },
        {
            'name': 'Prueba de Embarazo y Grupo Sanguíneo',
            'code': 'PREG-GS',
            'parameters': [
                env.ref('lims_management.param_pregnancy_test'),
                env.ref('lims_management.param_blood_type'),
                env.ref('lims_management.param_rh_factor'),
            ]
        }
    ]
    
    # Crear los análisis
    for analysis_info in analysis_data:
        # Buscar o crear el análisis
        analysis = env['product.template'].search([
            ('name', '=', analysis_info['name']),
            ('is_analysis', '=', True)
        ])
        
        if not analysis:
            analysis = env['product.template'].create({
                'name': analysis_info['name'],
                'default_code': analysis_info['code'],
                'type': 'service',
                'is_analysis': True,
                'categ_id': env.ref('lims_management.product_category_analysis_hematology').id,
                'list_price': 150.00,
            })
            
            # Agregar parámetros
            sequence = 10
            for param in analysis_info['parameters']:
                env['product.template.parameter'].create({
                    'product_tmpl_id': analysis.id,
                    'parameter_id': param.id,
                    'sequence': sequence,
                    'required': True
                })
                sequence += 10
            
            _logger.info(f"Análisis creado: {analysis.name}")
        else:
            _logger.info(f"Análisis ya existe: {analysis.name}")
    
    # Crear órdenes de laboratorio
    orders_created = []
    
    # Orden 1: Panel infeccioso para paciente masculino con resultados críticos
    order1 = env['sale.order'].create({
        'partner_id': patients[0].id,
        'is_lab_request': True,
        'order_line': [(0, 0, {
            'product_id': env['product.template'].search([
                ('name', '=', 'Panel de Enfermedades Infecciosas')
            ]).product_variant_id.id,
            'product_uom_qty': 1
        })]
    })
    order1.action_confirm()
    orders_created.append(order1)
    _logger.info(f"Orden creada: {order1.name} para {order1.partner_id.name}")
    
    # Orden 2: Prueba de embarazo para paciente femenina
    order2 = env['sale.order'].create({
        'partner_id': patients[1].id,
        'is_lab_request': True,
        'order_line': [(0, 0, {
            'product_id': env['product.template'].search([
                ('name', '=', 'Prueba de Embarazo y Grupo Sanguíneo')
            ]).product_variant_id.id,
            'product_uom_qty': 1
        })]
    })
    order2.action_confirm()
    orders_created.append(order2)
    _logger.info(f"Orden creada: {order2.name} para {order2.partner_id.name}")
    
    # Orden 3: Panel infeccioso con resultados normales
    order3 = env['sale.order'].create({
        'partner_id': patients[2].id,
        'is_lab_request': True,
        'order_line': [(0, 0, {
            'product_id': env['product.template'].search([
                ('name', '=', 'Panel de Enfermedades Infecciosas')
            ]).product_variant_id.id,
            'product_uom_qty': 1
        })]
    })
    order3.action_confirm()
    orders_created.append(order3)
    _logger.info(f"Orden creada: {order3.name} para {order3.partner_id.name}")
    
    # Generar muestras y resultados
    for order in orders_created:
        # Generar muestra
        order.action_generate_samples()
        
        # Obtener la muestra generada
        sample = env['stock.lot'].search([
            ('lab_request_id', '=', order.id)
        ], limit=1)
        
        if sample:
            # Marcar como recolectada
            sample.action_collect()
            _logger.info(f"Muestra {sample.name} marcada como recolectada")
            
            # Obtener las pruebas
            tests = env['lims.test'].search([
                ('sample_id', '=', sample.id)
            ])
            
            for test in tests:
                # Marcar en análisis
                test.action_start_analysis()
                
                # Completar resultados según el caso
                if order == order1:  # Resultados críticos
                    for result in test.result_ids:
                        if result.parameter_id.code == 'HIV-AB':
                            result.value_selection = 'Reactivo'  # Crítico
                        elif result.parameter_id.code == 'HBSAG':
                            result.value_selection = 'No Reactivo'  # Normal
                        elif result.parameter_id.code == 'VDRL':
                            result.value_selection = 'Débilmente Reactivo'  # Anormal
                            
                elif order == order2:  # Prueba de embarazo
                    for result in test.result_ids:
                        if result.parameter_id.code == 'HCG-QUAL':
                            result.value_selection = 'Positivo'  # Anormal
                        elif result.parameter_id.code == 'ABO':
                            result.value_selection = 'A'  # Normal
                        elif result.parameter_id.code == 'RH':
                            result.value_selection = 'Negativo'  # Normal con nota
                            
                elif order == order3:  # Resultados normales
                    for result in test.result_ids:
                        if result.parameter_id.code == 'HIV-AB':
                            result.value_selection = 'No Reactivo'  # Normal
                        elif result.parameter_id.code == 'HBSAG':
                            result.value_selection = 'No Reactivo'  # Normal
                        elif result.parameter_id.code == 'VDRL':
                            result.value_selection = 'No Reactivo'  # Normal
                
                # Marcar prueba como completada
                test.action_complete()
                _logger.info(f"Prueba {test.name} completada con resultados")
    
    cr.commit()
    
    # Mostrar resumen
    print("\n=== RESUMEN DE ÓRDENES CREADAS ===")
    for order in orders_created:
        print(f"\nOrden: {order.name}")
        print(f"Paciente: {order.partner_id.name}")
        
        # Obtener pruebas
        tests = env['lims.test'].search([
            ('lab_request_id', '=', order.id)
        ])
        
        for test in tests:
            print(f"  Análisis: {test.analysis_id.name}")
            print("  Resultados:")
            
            for result in test.result_ids:
                status_icon = "🟢" if result.result_status == 'normal' else ("🔴" if result.result_status == 'critical' else "🟡")
                print(f"    {status_icon} {result.parameter_name}: {result.value_display} ({result.result_status})")
                if result.notes:
                    print(f"       Nota: {result.notes[:80]}...")
    
    print(f"\n✅ {len(orders_created)} órdenes creadas exitosamente")
    print("🔍 Puede revisar los resultados en el menú 'Laboratorio > Resultados > Pruebas'")


if __name__ == '__main__':
    db_name = 'lims_demo'
    
    try:
        registry = odoo.registry(db_name)
        with registry.cursor() as cr:
            create_test_orders_with_selection_params(cr)
    except Exception as e:
        _logger.error(f"Error al crear órdenes de prueba: {str(e)}")
        raise