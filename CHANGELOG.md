# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Changed

- Pull request descriptions are written for a technical reviewer: domain decisions and tradeoffs in the spec's terms, with implementation detail left to the spec and the diff.
- Specs and pull requests aim for 1-3 essential requirements and criteria, key choices are written as defendable decisions, and splitting a feature into several pull requests needs explicit approval.

### Fixed

- The Stop hook runs the tests of the worktree the session is working in, including paths with non-ASCII characters, and never those of another repository.
