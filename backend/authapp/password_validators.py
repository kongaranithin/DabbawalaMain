import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class CustomPasswordValidator:
    def validate(self, password, user=None):
        # Must start with uppercase, contain at least one symbol and one number
        if not re.match(r'^[A-Z]', password):
            raise ValidationError(_('Password must start with an uppercase letter.'), code='no_uppercase_start')
        if not re.search(r'[0-9]', password):
            raise ValidationError(_('Password must contain at least one number.'), code='no_number')
        if not re.search(r'[!@#$%^&*()_+\-=[\]{};:\'",.<>/?]', password):
            raise ValidationError(_('Password must contain at least one symbol.'), code='no_symbol')

    def get_help_text(self):
        return _('Your password must start with an uppercase letter, contain at least one symbol, and at least one number.')
