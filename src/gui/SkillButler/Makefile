.PHONY: project open build clean

# 需要 XcodeGen: brew install xcodegen
project:
	xcodegen generate
	@echo "✅ Xcode project generated → open SkillButler.xcodeproj"

open: project
	open SkillButler.xcodeproj

build:
	xcodebuild -project SkillButler.xcodeproj -scheme SkillButler -configuration Release build

clean:
	rm -rf SkillButler.xcodeproj
	rm -rf build
