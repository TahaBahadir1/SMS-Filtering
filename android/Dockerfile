FROM eclipse-temurin:17-jdk-jammy

ARG ANDROID_COMPILE_SDK=34
ARG ANDROID_BUILD_TOOLS=34.0.0
ARG CMDLINE_TOOLS_VER=11076708

ENV ANDROID_HOME=/opt/android-sdk
ENV PATH=${PATH}:${ANDROID_HOME}/cmdline-tools/latest/bin:${ANDROID_HOME}/platform-tools

RUN apt-get update && apt-get install -y --no-install-recommends curl unzip && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir -p ${ANDROID_HOME}/cmdline-tools && \
    curl -fsSL "https://dl.google.com/android/repository/commandlinetools-linux-${CMDLINE_TOOLS_VER}_latest.zip" -o /tmp/cmdline.zip && \
    unzip -q /tmp/cmdline.zip -d ${ANDROID_HOME}/cmdline-tools && \
    mv ${ANDROID_HOME}/cmdline-tools/cmdline-tools ${ANDROID_HOME}/cmdline-tools/latest && \
    rm /tmp/cmdline.zip && \
    yes | sdkmanager --licenses > /dev/null && \
    sdkmanager "platform-tools" "platforms;android-${ANDROID_COMPILE_SDK}" "build-tools;${ANDROID_BUILD_TOOLS}"

WORKDIR /workspace
COPY . .

RUN sed -i 's/\r$//' gradlew && chmod +x gradlew && \
    echo "sdk.dir=${ANDROID_HOME}" > local.properties

CMD ["sh", "-c", "./gradlew assembleDebug assembleRelease && mkdir -p /out && cp app/build/outputs/apk/debug/app-debug.apk /out/sms-filtering-debug.apk && cp app/build/outputs/apk/release/app-release-unsigned.apk /out/sms-filtering-release-unsigned.apk"]
