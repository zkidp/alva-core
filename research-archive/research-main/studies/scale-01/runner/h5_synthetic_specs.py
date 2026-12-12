"""Six new public H5 tasks and public acceptance checks. No sealed inputs."""
TASKS = [
 {"id":"SYN-L1", "category":"L", "text":'在 build.model.state_from_label 中增加状态别名：输入 "SYNTHETIC_READY" 应返回 built，其他输入行为保持。',
  "changes":[["build.model.state_from_label", 's == "BUILT"', 's == "BUILT" || s == "SYNTHETIC_READY"']],
  "assertions":'assert_eq!(build_model::state_from_label("SYNTHETIC_READY".into()), build_model::BuildState::Built); assert_eq!(build_model::state_from_label("other".into()), build_model::BuildState::Pending);'},
 {"id":"SYN-L2", "category":"L", "text":'修改 store.model.text_response：返回记录的长度字段应等于传入正文的字节长度，包括空正文；状态、正文和内容类型保持。',
  "changes":[["store.model.text_response", 'head_content_length: 0', 'head_content_length: len(body)']],
  "assertions":'let r=store_model::text_response(201, vec![65,66,67]); assert_eq!(r.head_content_length,3); assert_eq!(r.status,201); assert_eq!(r.body,vec![65,66,67]); assert_eq!(r.content_type,"text/plain"); assert_eq!(store_model::text_response(200,vec![]).head_content_length,0);'},
 {"id":"SYN-X1", "category":"X", "text":'为两个组件添加合成诊断前缀：build.model.report_line 的整行开头和 store.model.xml_error 的消息内容开头都添加 "SYNTHETIC:"。其余状态、代码和格式保持。',
  "changes":[["build.model.report_line", 'concat(p.name, concat(" ", state_label(p.state)))', 'concat("SYNTHETIC:", concat(p.name, concat(" ", state_label(p.state))))'],
             ["store.model.xml_error", 'concat(message, "</Message></Error>")', 'concat(concat("SYNTHETIC:", message), "</Message></Error>")']],
  "assertions":'let p=build_model::Package { name:"p".into(),source_hash:"".into(),deps:vec![],state:build_model::BuildState::Pending,output_hash:"".into(),prev_source_hash:"".into(),dep_outputs:std::collections::HashMap::new() }; assert_eq!(build_model::report_line(p),"SYNTHETIC:p PENDING"); let r=store_model::xml_error(400,"E".into(),"bad".into()); assert_eq!(r.status,400); assert!(String::from_utf8(r.body).unwrap().contains("<Message>SYNTHETIC:bad</Message>"));'},
 {"id":"SYN-X2", "category":"X", "text":'同步合成兼容配置的三个位置：build.model.deps_to_string 与 build.model.deps_from_string 使用竖线分隔依赖并保留空输入行为；store.model.xml_response 的内容类型改为 "application/xml; charset=utf-8"，其余字段保持。',
  "changes":[["build.model.deps_to_string", 'join(deps, ",")', 'join(deps, "|")'],
             ["build.model.deps_from_string", 'split(line, ",")', 'split(line, "|")'],
             ["store.model.xml_response", 'content_type: "application/xml"', 'content_type: "application/xml; charset=utf-8"']],
  "assertions":'assert_eq!(build_model::deps_to_string(vec!["a".into(),"b".into()]),"a|b"); assert_eq!(build_model::deps_from_string("a|b".into()),vec!["a".to_string(),"b".to_string()]); assert!(build_model::deps_from_string("".into()).is_empty()); let r=store_model::xml_response(202,vec![65]); assert_eq!(r.content_type,"application/xml; charset=utf-8"); assert_eq!(r.status,202); assert_eq!(r.body,vec![65]);'},
 {"id":"SYN-D1", "category":"D", "text":'读取没有名称的软件包描述时，现有错误消息 "package file missing name" 应改为 "package file missing name (synthetic)"；有效描述的行为保持。',
  "changes":[["build.model.parse_package", 'err("package file missing name")', 'err("package file missing name (synthetic)")']],
  "assertions":'assert_eq!(build_model::parse_package("".into()).unwrap_err(),"package file missing name (synthetic)"); assert_eq!(build_model::parse_package("name=p\\n".into()).unwrap().name,"p");'},
 {"id":"SYN-D2", "category":"D", "text":'普通可扩展标记响应当前返回内容类型 "application/xml"，应返回 "application/xml; charset=utf-8"；正文、状态和长度字段保持。',
  "changes":[["store.model.xml_response", 'content_type: "application/xml"', 'content_type: "application/xml; charset=utf-8"']],
  "assertions":'let r=store_model::xml_response(203,vec![88,89]); assert_eq!(r.content_type,"application/xml; charset=utf-8"); assert_eq!(r.status,203); assert_eq!(r.body,vec![88,89]); assert_eq!(r.head_content_length,0);'}]


def rust_check(task):
    return '\n#[cfg(test)] mod h5_public_acceptance { use super::*; #[test] fn acceptance() { ' + task['assertions'] + ' } }\n'
