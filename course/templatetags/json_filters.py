from django import template
from django.core.serializers.json import DjangoJSONEncoder
import json

register = template.Library()

@register.filter(name='json')
def json_filter(value):
    """
    Safely convert a Python object to JSON for use in templates
    """
    return json.dumps(value, cls=DjangoJSONEncoder)

@register.filter(name='pprint')
def pprint_filter(value):
    """
    Pretty print a Python object for debugging
    """
    return json.dumps(value, cls=DjangoJSONEncoder, indent=2)
