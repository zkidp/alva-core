#![allow(unused_imports, dead_code)]

use crate::{build_engine, build_main, build_model as bm, store_storage_commit as sc,
            store_storage_model as sm, store_storage_recovery as sr, store_storage_gc as sg,
            store_xml as sx, store_router as router, store_model};
use std::{collections::HashMap, fs, path::PathBuf, sync::atomic::{AtomicUsize, Ordering}};
type Text = String;
fn t(s: &str) -> Text { s.to_string() }
fn package(name: &str, deps: &[&str]) -> bm::Package {
    bm::Package { name: t(name), source_hash: t(""), deps: deps.iter().map(|s| t(s)).collect(),
        state: bm::BuildState::Pending, output_hash: t(""), prev_source_hash: t(""),
        dep_outputs: HashMap::new() }
}
struct Fixture(PathBuf);
impl Fixture {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let root = std::env::current_dir().unwrap().join("fixtures")
            .join(format!("{}-{}", std::process::id(), NEXT.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir_all(&root).unwrap();
        Self(root)
    }
    fn root(&self) -> Text { self.0.to_str().unwrap().replace('\\', "/") }
    fn put(&self, path: &str, bytes: impl AsRef<[u8]>) {
        let path = self.0.join(path);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, bytes).unwrap();
    }
    fn pkg(&self, name: &str, deps: &str, bytes: impl AsRef<[u8]>) {
        self.put(&format!("manifest/{name}"), deps);
        self.put(&format!("src/{name}"), bytes);
    }
    fn build(&self) -> Result<Text, Text> { build_engine::run_build(self.root()) }
    fn init_store(&self) { sr::recover(self.root()).unwrap(); }
    fn object(&self, bucket: &str, key: &str, body: &[u8]) {
        sc::put_object(self.root(), t(bucket), t(key), body.to_vec(), t("text/plain"), t("today")).unwrap();
    }
    fn meta(&self, bucket: &str, key: &str) -> PathBuf {
        PathBuf::from(sm::meta_path(self.root(), t(bucket), t(key)))
    }
}
impl Drop for Fixture {
    fn drop(&mut self) { let _ = fs::remove_dir_all(&self.0); }
}
fn row(key: &str) -> Text { format!("b\t{key}\tetag\t3\ttoday\ttext/plain") }
fn listing(keys: &[&str], prefix: &str, delimiter: &str) -> Text {
    sx::list_objects_xml(keys.iter().map(|k| row(k)).collect::<Vec<_>>().join("\n"), t(prefix), t(delimiter))
}
fn signed(method: &str, path: &str, query: &str) -> store_model::HttpRequest {
    use hmac::{Hmac, Mac};
    use sha2::{Sha256, Digest};
    fn hex(data: &[u8]) -> Text { data.iter().map(|b| format!("{b:02x}")).collect() }
    fn mac(key: &[u8], data: &[u8]) -> Vec<u8> {
        let mut h = Hmac::<Sha256>::new_from_slice(key).unwrap();
        h.update(data);
        h.finalize().into_bytes().to_vec()
    }
    let ts = "20260105T000000Z";
    let scope = "20260105/local/s3/aws4_request";
    let canonical = format!("{method}\n{path}\n{query}\nx-amz-date:{ts}\n\nx-amz-date\n{}", hex(&Sha256::digest(b"")));
    let sts = format!("AWS4-HMAC-SHA256\n{ts}\n{scope}\n{}", hex(&Sha256::digest(canonical)));
    let key = mac(&mac(&mac(&mac(b"AWS4testtest", b"20260105"), b"local"), b"s3"), b"aws4_request");
    let sig = hex(&mac(&key, sts.as_bytes()));
    store_model::HttpRequest { method: t(method), path: t(path), query: t(query), body: vec![],
        headers: HashMap::from([(t("x-amz-date"), t(ts)), (t("authorization"),
          format!("AWS4-HMAC-SHA256 Credential=test/{scope}, SignedHeaders=x-amz-date, Signature={sig}"))]) }
}
fn request(f: &Fixture, method: &str, path: &str, query: &str) -> (i64, Text) {
    let r = router::handle(f.root(), signed(method, path, query));
    (r.status, String::from_utf8(r.body).unwrap())
}

fn cli_build(f: &Fixture, mode: Option<&str>) -> std::process::Output {
    cli(f,mode,None)
}
fn cli_build_report(f: &Fixture, report: Option<&str>) -> std::process::Output {
    cli(f,None,report)
}
fn cli(f: &Fixture, mode: Option<&str>, report: Option<&str>) -> std::process::Output {
    let mut cmd=std::process::Command::new(std::env::current_exe().unwrap());
    cmd.args(["--exact","wp2::invoke_build_command","--nocapture"])
        .env("WP2_INVOKE_BUILD","1").env("ALVA_BUILD_ROOT",f.root())
        .env_remove("ALVA_BUILD_MODE").env_remove("ALVA_BUILD_REPORT");
    if let Some(mode)=mode { cmd.env("ALVA_BUILD_MODE",mode); }
    if let Some(report)=report { cmd.env("ALVA_BUILD_REPORT",report); }
    let mut output=cmd.output().unwrap();
    // The child exits from the test body after forwarding the actual command result.
    let prefix=b"\nrunning 1 test\n";
    if output.stdout.starts_with(prefix) { output.stdout.drain(..prefix.len()); }
    output
}
#[test]
fn invoke_build_command() {
    if std::env::var_os("WP2_INVOKE_BUILD").is_none() { return; }
    match build_main::main() {
        Ok(()) => std::process::exit(0),
        Err(e) => { eprintln!("{e}"); std::process::exit(1); }
    }
}

#[test]
fn assertion_01() {
let f=Fixture::new(); f.init_store(); f.object("alpha","k",b"x"); f.object("beta","k",b"x"); f.object("xalpha","k",b"x");
    let (status,xml)=request(&f,"GET","/","bucket-prefix=beta&bucket-prefix=%61l");
    assert_eq!(status,200); assert!(xml.contains("<Name>alpha</Name>"),"{xml}");
    assert!(!xml.contains("<Name>beta</Name>") && !xml.contains("<Name>xalpha</Name>"),"{xml}");
}

#[test]
fn assertion_02() {
let f=Fixture::new(); f.init_store(); f.object("alpha","k",b"x"); f.object("beta","k",b"x");
    let (status, default)=request(&f,"GET","/","");
    assert_eq!(status,200);
    assert_eq!(request(&f,"GET","/","bucket-prefix=alpha&bucket-prefix="),(200,default.clone()));
    assert!(default.contains("<Name>alpha</Name>") && default.contains("<Name>beta</Name>"));
    assert_eq!(request(&f,"GET","/","bucket-prefix=none"),(200,t("<?xml version=\"1.0\"?><ListAllMyBucketsResult><Buckets></Buckets></ListAllMyBucketsResult>")));
}

#[test]
fn assertion_03() {
let f=Fixture::new(); f.init_store(); f.object("alpha","logs/a",b"x"); f.object("alpha","data/b",b"x");
    let (status,xml)=request(&f,"GET","/alpha","prefix=logs%2F&bucket-prefix=none");
    assert_eq!(status,200); assert!(xml.contains("<Key>logs/a</Key>") && !xml.contains("data/b"),"{xml}");
}

#[test]
fn assertion_04() {
let f=Fixture::new(); f.init_store();
    for bucket in ["log-alpha","other","log-beta"] { f.object(bucket,"k",b"x"); }
    let (baseline_status,baseline)=request(&f,"GET","/","");
    let (status,filtered)=request(&f,"GET","/","bucket-prefix=log-");
    assert_eq!((baseline_status,status),(200,200));
    fn log_names(xml: &str) -> Vec<&str> {
        xml.split("<Name>").skip(1).map(|tail|tail.split("</Name>").next().unwrap())
            .filter(|name|name.starts_with("log-")).collect()
    }
    assert_eq!(log_names(&filtered),log_names(&baseline));
    assert_eq!(log_names(&filtered).len(),2);
}
