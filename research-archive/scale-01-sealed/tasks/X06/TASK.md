# 区分桶删除和对象删除的未找到错误

1. 通过 HTTP 删除不存在的桶时，返回 404 和 XML 错误码 `NoSuchBucket`。存储组件的桶删除入口应同时返回独立于对象未找到的诊断码 `E_STORAGE_011`，原因仍为 `bucket not found`。
2. 删除不存在的对象仍为 404 和 `NoSuchKey`，非空桶仍为 409 和 `BucketNotEmpty`。删除存在的空桶仍返回 204。
