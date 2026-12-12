# 紧凑投影文法

以下是当前实现的规范输出。引号中的标点是终结符。列表允许末尾分隔符，源文本可含 `//` 行注释。

```text
module       = "module" path "version" string ";" declaration*
declaration  = ("dep" | "rust_dep") path string ";"
             | ("cap" | "export") names ";"
             | "type" name "=" (type | "enum" "{" names? "}"
                                    | "record" "{" parameters? "}") ";"
             | signature contract* body
             | "extern" signature "unsafe"? "=" string ";"
             | "test" name body
             | "bench" name ("budget" signed_int)? "setup" body body
signature    = "fn" path "(" parameters? ")" "->" type "pure"? ("eff" names)?
contract     = ("pre" | "post" | "inv") expr
parameters   = parameter ("," parameter)*
parameter    = name ":" type
names        = name ("," name)*
type         = primitive | path | "vec" "<" type ">"
             | ("map" | "result") "<" type "," type ">"
body         = "{" sequence? "}"
sequence     = expr (";" sequence)? | "let" name (":" type)? "=" expr ";" sequence
expr         = literal | name | "(" expr ")" | path "(" arguments? ")"
             | "@" name "(" arguments ")" | expr "." name | path "::" name
             | "!" expr | expr infix expr | expr "as" type
             | "if" expr body "else" (body | if_expression)
             | "do" body | "block" "{" (expr (";" expr)*)? "}"
             | expr "?" | expr "catch" name body | "raise" expr
             | "for" name "in" "range" "(" expr "," expr ")" accumulator body
             | "loop" accumulator ("inv" expr)? "while" expr body
             | ("any" | "all" | "find") name "in" expr body
             | "match" path expr "{" arm ("," arm)* "}"
             | path "{" fields? "}" | path "{" ".." expr ("," fields)? "}"
             | "vec" "<" type ">" "[" arguments? "]"
             | "map" "<" type "," type ">" "{" entries? "}"
accumulator  = "with" name ":" type "=" expr
arm          = name "=>" (expr | body)
fields       = name ":" expr ("," name ":" expr)*
entries      = expr ":" expr ("," expr ":" expr)*
arguments    = expr ("," expr)*
path         = name ("." name)*
```

- 优先级从高到低为字段和 `?`、一元 `!`、`as`、乘除取余、加减、比较、`&&`、`||`、`catch`。比较不结合。输入也接受 `not`、`mod`、`and` 和 `or`。
- 局部标识符检查不允许点号。调用和类型可用点分限定名，字段用点号，枚举变体用 `Type::variant`。反引号保留已有名称的原始拼写，也可消解本地同名函数与内建别名。
- 原语类型包括 `i8/i16/i32/i64/u8/u16/u32/u64/f32/f64/bool/string/bytes/nil`。字面量包括有符号整数、`u` 后缀无符号整数、小数或指数浮点数、字符串、布尔、`nil` 和 `0x"…"` 字节串。非有限浮点用 `float_bits("…")` 保留 64 位编码。
- 名字相同的普通调用和专用节点保持独立，例如 `len(xs)` 和 `@len(xs)`。专用 map contains 写成 `@map_contains(m, k)`，向量 contains 写成 `@contains(xs, x)`。结果节点使用 `ok(x)`、`err(x)`，同名普通调用用反引号。
- 函数体的顶层序列保留为表达式列表。普通分隔块的两个或更多表达式映射成 Block。顺序 `let` 吸收剩余项。显式 `block` 保留空块、单元素块和作用域形状，`do` 可作为表达式嵌入顺序绑定。控制条件中需要消歧的 record 字面量用圆括号分组。
- `?` 固定生成名为 `e` 的捕获绑定和 `raise e` 处理器。其他绑定名保留为 `catch`，以保持修订哈希。规范输出保留所有二元拼接的结合形状。
- Host 的紧凑模式投影函数体和声明、直接被调函数声明、引用的类型声明。完整模块解析和投影用于往返验证，现有源文件入口仍读 S-expression。
