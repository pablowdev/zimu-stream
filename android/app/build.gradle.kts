import java.io.File

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

// La version es la misma que la de la PC: sale de server.py. -PappVersion y -PupdateUrl son solo para probar las actualizaciones.
val appVersion = (findProperty("appVersion") as String?)
    ?: Regex("(?m)^VERSION = \"([0-9.]+)\"").find(rootDir.resolve("../server.py").readText())!!.groupValues[1]
val updateUrl = (findProperty("updateUrl") as String?)
    ?: "https://github.com/pablowdev/zimu-stream/releases/latest/download/version.json"

// Adonde avisa que alguien la usa (Uso.kt): las de prueba, a ningun lado salvo que se diga con -PusoUrl
val usoUrl = findProperty("usoUrl") as String?

// -PappId arma la que se instala encima de las de antes de la 3.0 y las pasa a esta (Mudanza.kt)
val appId = (findProperty("appId") as String?) ?: "stream.zimu.app"

android {
    namespace = "stream.zimu.app"
    compileSdk = 36

    defaultConfig {
        applicationId = appId
        manifestPlaceholders["deAntes"] = (appId != "stream.zimu.app").toString()
        manifestPlaceholders["entrada"] = appId + if (appId == "stream.zimu.app") ".Inicio" else ".MainActivity"
        minSdk = 24
        targetSdk = 35
        versionCode = appVersion.split(".").map { it.toInt() }.let { (a, b, c) -> a * 10_000 + b * 100 + c }
        versionName = appVersion
        buildConfigField("String", "UPDATE_URL", "\"$updateUrl\"")
        buildConfigField("String", "USO_URL", "\"${usoUrl ?: "https://zimu.stream/uso"}\"")
    }

    buildFeatures {
        buildConfig = true
    }

    val ksPath = System.getenv("ZIMU_KEYSTORE") ?: ""
    val ksPass = System.getenv("ZIMU_KEYSTORE_PASS") ?: ""
    val keyAliasEnv = System.getenv("ZIMU_KEY_ALIAS") ?: "zimu-stream"
    val keyPassEnv = System.getenv("ZIMU_KEY_PASS") ?: ksPass
    val hasReleaseKey = ksPath.isNotBlank() && File(ksPath).isFile && ksPass.isNotBlank()

    signingConfigs {
        if (hasReleaseKey) {
            create("release") {
                storeFile = File(ksPath)
                storePassword = ksPass
                keyAlias = keyAliasEnv
                keyPassword = keyPassEnv
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            signingConfig = if (hasReleaseKey) {
                signingConfigs.getByName("release")
            } else {
                signingConfigs.getByName("debug")
            }
        }
        debug {
            isDebuggable = true
            buildConfigField("String", "USO_URL", "\"${usoUrl ?: ""}\"")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    packaging {
        resources {
            excludes += setOf("/META-INF/{AL2.0,LGPL2.1}")
        }
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.activity:activity-ktx:1.10.0")
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.google.mlkit:translate:17.0.3")
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")

    testImplementation("junit:junit:4.13.2")
}
