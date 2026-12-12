# SCALE-01 核心对外接口清单

这份清单约束 S2–S4 新增模块与 S1 核心之间的依赖。新增模块只能引用下列核心导出。任务参考解须保留这些导出、函数签名和类型定义。

构建侧选用状态表示和包清单的读写边界，存储侧选用对象与桶的查询边界及基本响应表示。清单包含这些签名引用的核心类型。选取依据为组件职责。

## `build.model`

S1 源文件 `core/build_system/src/model.alva`。

```alva
type BuildState = enum { pending, built, cached, failed };
type Package = record { name: string, source_hash: string, deps: vec<string>, state: BuildState, output_hash: string, prev_source_hash: string, dep_outputs: map<string, string> };
fn state_label(s: BuildState) -> string pure
fn serialize_package(p: Package) -> string pure
fn parse_package(text: string) -> result<Package, string> pure
fn find_package(pkgs: vec<Package>, name: string) -> result<Package, string> pure
```

## `store.model`

S1 源文件 `core/store_split/src/model.alva`。

```alva
type RouteResult = record { status: i64, content_type: string, body: bytes, head_content_length: i64 };
fn text_response(status: i64, body: bytes) -> RouteResult pure
```

## `store.storage_model`

S1 源文件 `core/store_split/src/storage_model.alva`。

```alva
type StorageError = record { code: string, module: string, function: string, bucket: string, key: string, operation: string, cause: string, recovery: string };
type StoredObject = record { body: bytes, size: i64, etag: string, content_type: string, modified_at: string };
```

## `store.storage_commit`

S1 源文件 `core/store_split/src/storage_commit.alva`。

```alva
fn head_object(data_root: string, bucket: string, key: string) -> result<store.storage_model.StoredObject, store.storage_model.StorageError> eff io
fn list_objects(data_root: string, bucket: string) -> result<string, store.storage_model.StorageError> eff io
fn list_buckets(data_root: string) -> result<string, store.storage_model.StorageError> eff io
fn bucket_exists(data_root: string, bucket: string) -> bool eff io
```

清单共 14 项。S1 的 16 个模块共导出 110 项（包括组合入口），允许上限为 36 项。计数按模块限定名去重。同名、不同模块的导出分别计数。
