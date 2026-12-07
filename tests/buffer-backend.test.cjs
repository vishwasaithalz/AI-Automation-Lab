"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const bridge = require("../social/buffer/hosted/api/bridge.js");

const { verifySource, validateUrl } = bridge._test;

test("only exact approved Instagram URL passes", () => {
  assert.equal(validateUrl("https://www.instagram.com/nostalgia.exe.in/", "instagram"), true);
  assert.equal(validateUrl("https://www.instagram.com/nostalgia.exe.fake/", "instagram"), false);
  assert.equal(validateUrl("https://www.instagram.com/nostalgia.exe.in.evil.example", "instagram"), false);
  assert.equal(validateUrl("http://instagram.com/nostalgia.exe.in", "instagram"), false);
});

test("only exact Facebook Page URL passes", () => {
  assert.equal(validateUrl("https://www.facebook.com/nostalgiaexe/", "facebook"), true);
  assert.equal(validateUrl("https://www.facebook.com/nostalgiaexe.fakesite", "facebook"), false);
});

test("rejects media outside the authorized immutable GitHub release", () => {
  const allowed = {
    action: "queue",
    index: 1,
    caption: "NOSTALGIA.EXE ARCHIVE 01/60 The original image memory. #NostalgiaEXE",
    video_url: "https://github.com/vishwasaithalz/AI-Automation-Lab/releases/download/nostalgia-reels-2026/01_white-shoe-sunday.mp4",
  };
  assert.equal(verifySource(allowed).index, 1);
  assert.throws(() => verifySource({ ...allowed, video_url: "https://evil.test/01_white-shoe-sunday.mp4" }));
  assert.throws(() => verifySource({ ...allowed, video_url: allowed.video_url + "?token=secret" }));
  assert.throws(() => verifySource({ ...allowed, index: 2 }));
  assert.throws(() => verifySource({ ...allowed, caption: "Wrong caption" }));
  assert.throws(() => verifySource({ ...allowed, video_url: allowed.video_url.replace("01_", "02_") }));
});

test("refuses unauthenticated requests before using Buffer", async () => {
  let status, output;
  const req = {
    method: "POST",
    headers: {},
    body: { action: "check" },
  };
  const res = {
    setHeader() { return this; },
    status(n) { status = n; return this; },
    json(obj) { output = obj; return this; },
  };
  await bridge(req, res);
  assert.equal(status, 401);
  assert.equal(output.ok, false);
});
