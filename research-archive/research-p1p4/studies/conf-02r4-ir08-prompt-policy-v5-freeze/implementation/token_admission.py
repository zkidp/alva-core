"""Exact-next-request token admission using the provider count endpoint."""
from __future__ import annotations
MAX_REQUESTS=12;MAX_TOTAL=120000;OUTPUT_RESERVE=16384;ENDPOINT='https://api.openai.com/v1/responses/input_tokens'
def parse_count(response):
    if not isinstance(response,dict) or response.get('object')!='response.input_tokens' or type(response.get('input_tokens')) is not int or response['input_tokens']<0:raise ValueError('TOKEN_COUNTER_INVALID')
    return response['input_tokens']
def admit(next_ordinal,cumulative_actual_total,predicted_input_tokens):
    if next_ordinal>MAX_REQUESTS:return {'admit':False,'terminal':'TOKEN_ADMISSION_CAP','reason':'REQUEST_CAP'}
    total=cumulative_actual_total+predicted_input_tokens+OUTPUT_RESERVE
    return {'admit':total<=MAX_TOTAL,'terminal':None if total<=MAX_TOTAL else 'TOKEN_ADMISSION_CAP','projected_all_in':total,'cached_input_deducted':False}
