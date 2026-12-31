# Plugins

Riktig doesn't know about frameworks and tools; their plugins can fill the gap, in two ways:

- **Refuse more.** E.g. a pytest plugin refuses a rename that changes whether something is recognized as a test (the naming pattern is configurable).
- **Carry a change further.** E.g. update an entry point named in a configuration file, or a code generator's input when a rename touches generated code; or a Claude plugin writes the notice to a public API's callers.

## To design

- How plugins are found, and how they are trusted, since a plugin runs with the user's permissions.
- A plugin may add refusals, but never remove one.
- Edits from a plugin join the same all-or-nothing change.
- Framework knowledge now inside the tools moves to plugins.

## Framework knowledge in the tools

- Python: the names pytest looks up, with its `python_functions` and `python_classes` settings, hooks and fixtures, reported with `framework-may-use`; its `pythonpath` setting; and what code pytest may give.
  Also the names `unittest` looks up, which are refused.
- Java: `framework-may-use` for annotations of libraries, with an exception for JUnit's in Rename; a refusal of code that uses Lombok.
- C++: refusals of names libraries look up, such as GoogleTest's `SetUp` and `TearDown`, nlohmann/json's `to_json` and `from_json`, fmt's `format_as`, and the `serialize` of Boost.Serialization and cereal.

Open:

- `unittest` is in the standard library, whose names the [principles](correctness-and-refusal-principles.md#members-with-a-role) have the tools refuse to change: does its knowledge move too?
- The C++ refusals protect users who have no plugin: does removing them wait until a plugin takes over?
- The C++ refusals also differ from [limitations.md](limitations.md#reflection-and-dynamic-access), which says that no refactoring refuses because of a framework's rule.

## Real cases

From released tools run on open-source projects, with builds and tests before and after.
The search looked for such cases, so it says nothing about how common they are.

### Accepted, then broke

"Silent": the build passed and no test newly failed.
"Warned": about the framework or string, not `visible-outside-workspace`.

Not warned:

- pendulum: [Move to Module of a pytest test](https://github.com/python-pendulum/pendulum/blob/74e7b19cba01de22b8cc44612143243aff4d0813/tests/date/test_behavior.py#L22); silent: test no longer runs (file pattern).
- eShopOnWeb: [Rename of a Razor page parameter](https://github.com/dotnet-architecture/eShopOnWeb/blob/4da8212117e87d808d4bbc7da6286fd2147ce606/src/Web/Pages/Shared/_pagination.cshtml#L4-L10); silent: paging stops.
- microblog: [Rename of a Flask view](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/main/routes.py#L62); silent: login page fails.
- MediatR: [Make Method Static of an xUnit test](https://github.com/jbogard/MediatR/blob/1fad4c7a35c8dd4e733a0f8d43e28eddc1aa5f5b/test/MediatR.Tests/SendTests.cs#L215); build fails: xUnit passes no arguments.
- DesktopClock (WPF): [Rename, Move Static Member of a WPF converter used in XAML](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml#L61); build fails.
- spring-petclinic: [Rename of a Spring Data query](https://github.com/spring-projects/spring-petclinic/blob/3be767b4d6ebde5e331302c546d31a3e6884737c/src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java#L45); tests fail.
- spring-petclinic: [Rename of a getter used in a template](https://github.com/spring-projects/spring-petclinic/blob/3be767b4d6ebde5e331302c546d31a3e6884737c/src/main/resources/templates/vets/vetList.html#L21); a test fails.
- Flask tutorial: [Rename of a view used in a template](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/templates/base.html#L11); tests fail.
- eShopOnWeb: [Rename of a minimal API parameter (query string)](https://github.com/dotnet-architecture/eShopOnWeb/blob/4da8212117e87d808d4bbc7da6286fd2147ce606/src/PublicApi/CatalogItemEndpoints/CatalogItemListPagedEndpoint.cs#L32); tests fail.

Warned:

- commons-cli: [Make Method Static of a JUnit test](https://github.com/apache/commons-cli/blob/b9cbbbf9ca965e04f63289989893cb04631aaa48/src/test/java/org/apache/commons/cli/TypeHandlerTest.java#L192); silent: JUnit skips static tests.
- hamcrest: [Make Method Static of a JUnit test](https://github.com/hamcrest/JavaHamcrest/blob/3d58e993a5d12e65ec1309497cf8fab4bf5f3645/hamcrest/src/test/java/org/hamcrest/MatcherAssertTest.java#L50); silent: JUnit skips static tests.
- Radarr: [Rename of an NUnit test source](https://github.com/Radarr/Radarr/blob/e4072a15adfa6922d3a5732b6a00ccd5cabdf7b9/src/NzbDrone.Common.Test/InstrumentationTests/SentryTargetFixture.cs#L102); a test fails.
- commons-cli: [Rename of a JUnit method source](https://github.com/apache/commons-cli/blob/b9cbbbf9ca965e04f63289989893cb04631aaa48/src/test/java/org/apache/commons/cli/TypeHandlerTest.java#L185); a test fails.
- Flask tutorial: [Rename of a pytest fixture](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/tests/test_db.py#L19); a test fails.

Also without warning, less certain:

- DesktopClock (WPF): Rename of [Settings.cs:247](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/Properties/Settings.cs#L247) and [MainWindow.xaml.cs:49](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml.cs#L49), bound in XAML; run-time effect not seen.
- lucene-solr: Rename of [KeywordAttributeImpl.java:25](https://github.com/apache/lucene-solr/blob/30b22298bacb5238437864128bc9005d49d0d3ed/lucene/core/src/java/org/apache/lucene/analysis/tokenattributes/KeywordAttributeImpl.java#L25) changes the output of `reflectAsString`, Lucene's own reflection, not a framework.

### Rightly refused

The change made by hand broke something or changed behavior.

- cookiecutter: Rename of [a function a mock names](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/generate.py#L327); [Move to Module](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/prompt.py#L406); Rename of a [click parameter](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/cli.py#L184).
- microblog: Rename of an [SQLAlchemy model](https://github.com/miguelgrinberg/microblog/blob/a975ef64864354867c88e0ed3a17ba7d17dca752/app/models.py#L338) (changes the table name).
- Flask tutorial: Rename of a [view parameter](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/blog.py#L88); [Move to Module](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/examples/tutorial/flaskr/db.py#L42).
- DesktopClock: Rename of an [event handler](https://github.com/danielchalmers/DesktopClock/blob/56c1520f7cd229074aea78957eca5e7c8fd3daea/DesktopClock/MainWindow.xaml.cs#L594) named in XAML (changing both by hand builds).
- abseil: Move Static Member of [`PrintTo`](https://github.com/abseil/abseil-cpp/blob/c8713eceb8a95713b52c067c735ef4dd8cdba460/absl/strings/cordz_test.cc#L52); Rename of [`AbslStringify`](https://github.com/abseil/abseil-cpp/blob/c8713eceb8a95713b52c067c735ef4dd8cdba460/absl/strings/str_cat_test.cc#L714).
- Bear: Rename of [`from_json`](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Configuration.cc#L30).

### Needlessly refused

The change made by hand passed the same tests.

- cookiecutter: Reorder Parameters of a [click command](https://github.com/cookiecutter/cookiecutter/blob/c88fbe921c97c58b65f1883ba90a0ab53cc91b34/cookiecutter/cli.py#L171).
- pendulum: Introduce Parameter with a default in a [pytest fixture](https://github.com/python-pendulum/pendulum/blob/74e7b19cba01de22b8cc44612143243aff4d0813/tests/date/test_behavior.py#L18).
- FTXUI: Rename of [`size`](https://github.com/ArthurSonzogni/FTXUI/blob/485a71504c6bd7125d77947019efeaac04b692c3/src/ftxui/component/radiobox.cpp#L166).
- Bear: Rename of [`to_json`](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Output.cc#L186) and [`from_json`](https://github.com/rizsotto/Bear/blob/14c2e0174a7196040cc54584465600fc4e1ea946/source/citnames/source/Output.cc#L203), called only by the project.
- jmxfetch (Lombok; Docker tests not run): Rename of [AppConfig.java:149](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/AppConfig.java#L149) and [App.java:291](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/App.java#L291), and Extract Constant in [AppConfig.java:110](https://github.com/DataDog/jmxfetch/blob/859d091856c8d9806c4a36d55b3b464952121575/src/main/java/org/datadog/jmxfetch/AppConfig.java#L110).
