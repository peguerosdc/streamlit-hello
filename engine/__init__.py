"""Motor UI-agnóstico del test diagnóstico Therapia.

La UI (Streamlit, NiceGUI, etc.) debe hablar con `engine.services`,
no con Supabase ni con detalles de sesión del framework.
"""

from engine.services.test_flow import TestFlowService

__all__ = ["TestFlowService"]
