(function () {
  const templates = [
    {
      slug: "personal.full_name",
      prompt: "Full legal name",
      type: "text",
      selectors: ["[data-automation-id='legalNameSection_fullName'] input"],
      labelKeywords: [
        ["full", "name"],
        ["legal", "name"]
      ]
    },
    {
      slug: "personal.first_name",
      prompt: "First name",
      type: "text",
      selectors: [
        "[data-automation-id='legalNameSection_firstName'] input",
        "#first_name",
        "#name--legalName--firstName",
        "input[name='name--legalName--firstName']"
      ],
      labelKeywords: [["first", "name"]],
      attributeKeywords: [
        ["first", "name"],
        ["given", "name"]
      ]
    },
    {
      slug: "personal.last_name",
      prompt: "Last name",
      type: "text",
      selectors: [
        "[data-automation-id='legalNameSection_lastName'] input",
        "#last_name",
        "#name--legalName--lastName",
        "input[name='name--legalName--lastName']"
      ],
      labelKeywords: [["last", "name"]],
      attributeKeywords: [
        ["last", "name"],
        ["family", "name"],
        ["surname"]
      ]
    },
    {
      slug: "contact.email",
      prompt: "Email address",
      type: "text",
      selectors: ["[data-automation-id='email-address'] input", "#email"],
      labelKeywords: [["email"]],
      attributeKeywords: [["email"]]
    },
    {
      slug: "contact.phone",
      prompt: "Phone number",
      type: "text",
      selectors: [
        "[data-automation-id='phone-number'] input",
        "#phone",
        "#phoneNumber--phoneNumber"
      ],
      labelKeywords: [["phone"], ["mobile"]],
      attributeKeywords: [
        ["phone"],
        ["mobile"]
      ]
    },
    {
      slug: "address.line1",
      prompt: "Address line 1",
      type: "text",
      selectors: ["#address--addressLine1"],
      labelKeywords: [
        ["address", "line"],
        ["street", "address"]
      ],
      attributeKeywords: [
        ["address", "line"],
        ["street"]
      ]
    },
    {
      slug: "address.city",
      prompt: "City",
      type: "text",
      selectors: ["#address--city"],
      labelKeywords: [["city"]],
      attributeKeywords: [["city"]]
    },
    {
      slug: "address.state",
      prompt: "State or region",
      type: "text",
      selectors: ["#address--countryRegion"],
      labelKeywords: [["state"], ["region"]],
      attributeKeywords: [
        ["state"],
        ["region"]
      ]
    },
    {
      slug: "address.postal_code",
      prompt: "Postal or ZIP code",
      type: "text",
      selectors: ["#address--postalCode"],
      labelKeywords: [
        ["postal"],
        ["zip"]
      ],
      attributeKeywords: [
        ["postal"],
        ["zip"]
      ]
    },
    {
      slug: "links.linkedin",
      prompt: "LinkedIn profile URL",
      type: "text",
      selectors: ["#urls\\[LinkedIn\\]"],
      labelKeywords: [["linkedin"]],
      attributeKeywords: [
        ["linkedin"],
        ["linkedin", "url"]
      ]
    },
    {
      slug: "links.portfolio",
      prompt: "Portfolio URL",
      type: "text",
      selectors: ["#urls\\[Portfolio\\]"],
      labelKeywords: [
        ["portfolio"],
        ["github"]
      ],
      attributeKeywords: [
        ["portfolio"],
        ["github"]
      ]
    },
    {
      slug: "eligibility.over_18",
      prompt: "Are you over 18?",
      type: "checkbox",
      labelKeywords: [
        ["18"],
        ["age"],
        ["over", "18"]
      ]
    },
    {
      slug: "eligibility.authorized_to_work",
      prompt: "Authorized to work",
      type: "checkbox",
      selectors: ["[data-automation-id='areYouLegallyAuthorizedToWorkIn'] input"],
      labelKeywords: [["authorized", "work"]]
    },
    {
      slug: "eligibility.requires_visa",
      prompt: "Requires visa",
      type: "checkbox",
      selectors: ["[data-automation-id='willYouNowOrInTheFuture'] input"],
      labelKeywords: [
        ["visa"],
        ["sponsorship"]
      ]
    },
    {
      slug: "experience.total_years",
      prompt: "Total years of experience",
      type: "number",
      selectors: ["[data-automation-id='totalYearsOfExperience'] input"],
      labelKeywords: [["total", "experience"]]
    },
    {
      slug: "experience.relevant_years",
      prompt: "Relevant years of experience",
      type: "number",
      selectors: ["[data-automation-id='relevantYearsOfExperience'] input"],
      labelKeywords: [["relevant", "experience"]]
    },
    {
      slug: "experience.current_title",
      prompt: "Current job title",
      type: "text",
      labelKeywords: [["current", "title"]]
    },
    {
      slug: "experience.current_company",
      prompt: "Current employer",
      type: "text",
      labelKeywords: [
        ["current", "company"],
        ["current", "employer"]
      ]
    },
    {
      slug: "compensation.salary_expectation",
      prompt: "Desired salary",
      type: "text",
      labelKeywords: [
        ["desired", "salary"],
        ["salary", "expectation"]
      ]
    },
    {
      slug: "education.highest_level",
      prompt: "Highest education",
      type: "text",
      labelKeywords: [
        ["highest", "education"],
        ["education", "level"]
      ]
    },
    {
      slug: "availability.start_date",
      prompt: "Earliest start date",
      type: "date",
      labelKeywords: [
        ["start", "date"],
        ["available", "start"]
      ]
    }
  ];

  function getAnswer(profile, slug) {
    if (slug === "personal.full_name") {
      return (
        profile.personal_info?.full_name ||
        profile.personal?.full_name ||
        `${profile.personal_info?.first_name ?? ""} ${profile.personal_info?.last_name ?? ""}`.trim()
      );
    }
    return slug.split(".").reduce((acc, key) => (acc ? acc[key] : undefined), profile);
  }

  window.QUESTION_TEMPLATES = templates;
  window.getAnswer = getAnswer;
})();
