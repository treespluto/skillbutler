.PHONY: project open build clean

# 需要 XcodeGen: brew install xcodegen
project:
	xcodegen generate
	@echo "✅ Xcode project generated → open SkillHousekeeper.xcodeproj"

open: project
	open SkillHousekeeper.xcodeproj

build:
	xcodebuild -project SkillHousekeeper.xcodeproj -scheme SkillHousekeeper -configuration Release build

clean:
	rm -rf SkillHousekeeper.xcodeproj
	rm -rf build
