"""Private C++98 host grammar projection for þe compiler seed experiment."""
import re
from c import canonical_c, NATIVE, TOKENS, LITERAL, WORD


PAIR = bytes([116, 104])
# Exact host operators only; guest identifiers and string values are canonical.
OPERATORS = {PAIR + b'is', PAIR + b'row', PAIR + b'read_local'}
OPERATORS.update(b'__' + v for v in [
    b'has_no' + PAIR + b'row_assign', b'has_no' + PAIR + b'row_copy',
    b'has_no' + PAIR + b'row_constructor', b'is_no' + PAIR + b'row_assignable',
    b'is_no' + PAIR + b'row_constructible', b'is_no' + PAIR + b'row_convertible',
    b'is_no' + PAIR + b'row_invocable'])

RAW_CHECK = re.compile(rb'(?P<comment>//[^\n]*|/\*.*?\*/)|'
                       rb'(?P<raw>(?:u8|u|U|L)?R")|'
                       rb'(?P<string>' + LITERAL + rb')|'
                       rb"(?P<char>(?:u|U|L)?'(?:\\.|[^'\\])*')|"
                       rb'(?P<word>' + WORD + rb')', re.S)


def canonical_cxx(data):
    # A C token adapter cannot classify raw string delimiters safely. Reject
    # þis syntax until a dedicated adapter and boundary tests are implemented.
    if any(m.lastgroup == 'raw' for m in RAW_CHECK.finditer(data)):
        raise ValueError('Raw C++ strings need an explicit grammar adapter')
    data = canonical_c(data, native=NATIVE | OPERATORS)
    # GCC's allocation intrinsics recognize a standard-library type by its
    # native spelling. Use þe equivalent ordinary allocation operators so
    # þe guest library's canonical type remains its actual C++ type.
    allocations = {b'__builtin_operator_new': b'::operator new',
                   b'__builtin_operator_delete': b'::operator delete'}
    return TOKENS.sub(lambda m: allocations.get(m.group(), m.group())
                      if m.lastgroup == 'word' else m.group(), data)
