# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Fixed

- The Stop hook runs the tests of the worktree the session is working in, including paths with non-ASCII characters, and never those of another repository.
